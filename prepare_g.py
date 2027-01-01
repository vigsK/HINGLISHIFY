"""Make run G's training data.

python prepare_g.py letters                             (CPU: the letter model spells Wikipedia's words)
python prepare_g.py gemma  --model outputs/F            (GPU or TPU: run F suggests Roman spellings for Wikipedia's words)
python prepare_g.py table                               (mixes human, letter-model and Gemma spellings into one table)
python prepare_g.py shards --rows 2400000               (CPU: draws the training rows and turns them into tokens)
"""
import argparse
import json
import math
import multiprocessing as mp
import os
import random
import re
import time
from collections import Counter
from pathlib import Path

import numpy as np

from translit.data import Item, held_out, load_words, val_items
from translit.letters import HINDI, Letters, human_words
from translit.pairs import wiki_lines
from translit.prompts import END, user_text
from translit.recipes import _spellings
from translit.rerank import load_counts
from translit.simulate import (GROUPS, Rows, banned_words, build_table, check_rows, count_kinds, describe, load_table, mix_spellings, read_scores,
                               save_table, shares, wiki_pieces)

CUT = 0.1       # share of the words in a question that are cut in two, so the model learns the letters inside its word pieces


def folder(a):
    out = Path(a.data, "hi", "generated", "g")
    out.mkdir(parents=True, exist_ok=True)
    return out


# 1. Suggestions of the letter model and of Gemma

def spell(word):
    return "\t".join([word, *(f"{r}\t{math.log(c):.3f}" for r, c in LETTERS.spell(word, HINDI, 40))]) + "\n"


def letters(a):
    """Roman spellings for every word, letter by letter. Run G itself used a faster C++ version of the same kind of model."""
    global LETTERS
    LETTERS = Letters(human_words(a.data, "hi"))
    words = [w for w in load_counts(a.data, "hi") if len(w) <= 24][:a.limit or None]
    folder(a)
    with mp.get_context("fork").Pool(a.workers) as pool, open(a.letters, "w", encoding="utf-8") as f:
        f.writelines(pool.imap(spell, words, chunksize=50))
    print(f"{len(words):,} words spelled")


def tuning_words(root):
    """Dev words outside validation, with what people wrote. Used only to weigh the two models."""
    val = {i.native for i in val_items(root, "hi") if i.kind == "word"} | {r for i in val_items(root, "hi") if i.kind == "word" for r in i.refs}
    human = {}
    for native, roman, count in load_words(root, "hi", "dev"):
        if native not in val:
            human.setdefault(native, {})[roman] = count
    return human


def suggest(a):
    """Ask run F for several Roman spellings of every common word. How often it gives a spelling shows how likely that is."""
    import jax
    from transformers import AutoTokenizer
    from translit import gemma_jax
    counts, banned, known = load_counts(a.data, "hi"), banned_words(a.data, "hi"), set(_spellings(a.data, "hi"))
    words = [w for w, c in counts.items() if c >= a.least and w not in banned and w not in known and 1 < len(w) <= 24]
    words = sorted(set(words[:a.limit or None]) | set(sorted(tuning_words(a.data))[:a.limit or None]), key=len)
    weights, config = gemma_jax.load(a.model)
    weights, write = jax.device_put(weights), gemma_jax.Writer(config, AutoTokenizer.from_pretrained(a.model), a.batch)
    print(f"{len(words):,} words for Gemma to spell", flush=True)
    start, path, size = time.time(), folder(a) / "gemma.tsv", a.batch // a.times
    with open(path, "w", encoding="utf-8") as f:
        for s in range(0, len(words), size):
            part = words[s:s + size]
            items = [Item(w, "hi", "n2r", "word", w, (), w) for w in part for _ in range(a.times)]
            found = write(weights, items, key=jax.random.key(s))
            for n, word in enumerate(part):
                spelled = Counter(x.lower() for x in found[n * a.times:(n + 1) * a.times] if x.isascii() and x.isalpha())
                if spelled:
                    f.write("\t".join([word, *(f"{r}\t{math.log(c):.3f}" for r, c in spelled.most_common())]) + "\n")
            if s // size % 50 == 0:
                f.flush()
                done, minutes = s + len(part), (time.time() - start) / 60
                print(f"{done:,} words, {minutes:.1f} min, {minutes / done * (len(words) - done):.1f} min left", flush=True)


# 2. The table

def table(a):
    """Choose how much to trust each model on the tuning words, then mix."""
    letters, gemma = read_scores(a.letters), read_scores(folder(a) / "gemma.tsv")
    tune = {w: h for w, h in tuning_words(a.data).items() if w in letters and w in gemma}

    def fit(weight):
        """How likely the mixed list makes the spellings that people really wrote. Higher is better."""
        total = 0.0
        for word, human in tune.items():
            mixed = mix_spellings({}, (shares(letters[word]), shares(gemma[word])), (0, 1 - weight, weight))
            total += sum(n * math.log(mixed.get(r, 0) + 0.01) for r, n in human.items()) / sum(human.values())
        return total / max(1, len(tune))

    scores = {w / 10: round(fit(w / 10), 3) for w in range(11)}
    best = max(scores, key=scores.get)
    print(f"{len(tune):,} tuning words. Fit for each share of Gemma: {scores}. Chosen: {best}")
    made = build_table(a.data, "hi", letters, gemma, without=(0.0, 1 - best, best))
    save_table(made, folder(a) / "spellings.tsv.gz")
    kinds = {}
    for sure, _ in made.values():
        kinds[sure] = kinds.get(sure, 0) + 1
    print(f"{len(made):,} words in the table: {kinds}")


# 3. Rows and tokens

def cut_words(text, share, rng):
    """" pehle din" as [" peh", "le din"]: the tokenizer then gives other pieces for the same letters."""
    parts, start = [], 0
    for word in re.finditer(r"\S{3,}", text):
        if rng.random() < share:
            at = rng.randint(word.start() + 1, word.end() - 1)
            parts.append(text[start:at])
            start = at
    return parts + [text[start:]]


class Encoder:
    """The same tokens as translit/prompts.py, but for many rows at once, and with some words cut in two."""

    def __init__(self, tok):
        self.tok = tok
        text = tok.apply_chat_template([{"role": "user", "content": "@"}], tokenize=False, add_generation_prompt=True)
        before, after = text.split("@")
        self.start = {d: self.ids([before + user_text("hi", d, "").rstrip()])[0] for d in ("r2n", "n2r")}
        self.close = self.ids([after])[0]

    def ids(self, texts):
        return self.tok(texts, add_special_tokens=False)["input_ids"]

    def __call__(self, rows, cut=0.0, seed=0):
        """[(token ids, where the answer starts)]"""
        rng = random.Random(seed)
        parts = [cut_words(" " + r.source, cut, rng) for r in rows]
        pieces = iter(self.ids([p for some in parts for p in some]))
        answers = self.ids([r.target + END for r in rows])
        out = []
        for row, some, answer in zip(rows, parts, answers):
            prompt = self.start[row.direction] + [i for _ in some for i in next(pieces)] + self.close
            out.append((prompt + answer, len(prompt)))
        return out


def write_shard(path, encoded, groups, longest=320):
    """Rows as one long list of tokens. Each row also keeps the number of its group."""
    groups = [GROUPS.index(g) for g, e in zip(groups, encoded) if len(e[0]) <= longest]
    encoded = [e for e in encoded if len(e[0]) <= longest]
    np.savez(path, ids=np.concatenate([np.array(i, dtype=np.uint32) for i, _ in encoded]),
             lengths=np.array([len(i) for i, _ in encoded], dtype=np.int32), answers=np.array([s for _, s in encoded], dtype=np.int32),
             groups=np.array(groups, dtype=np.int8))
    return len(encoded)


def make_shard(job):
    index, a, shards, size, out = job
    rows = SOURCE.shard(index, shards, size)
    check_rows(rows, a.data, "hi")
    kept = write_shard(out / f"{index:04d}.npz", ENCODE(rows, a.cut, index), [r.group for r in rows])
    if index == 0:
        (out / "sample.tsv").write_text("".join(f"{r.direction}\t{r.kind}\t{r.source}\t{r.target}\n" for r in rows[:400]), encoding="utf-8")
    return index, kept, count_kinds(rows), describe(rows, SOURCE.table) | {"too long": len(rows) - kept}


def write_report(done, out):
    """report.jsonl: one line for each shard, in the order of the training. Words and rows that pass the leak check only."""
    seen = set()
    with open(out / "report.jsonl", "w", encoding="utf-8") as f:
        for index, _, _, facts in done:
            words = facts.pop("words")
            facts["different words"], facts["new words"] = len(words), len(words - seen)
            seen |= words
            f.write(json.dumps({"shard": index} | facts | {"leak check": "passed"}) + "\n")
    print(f"{len(seen):,} different Hindi words in all the rows", flush=True)


def shards(a):
    global SOURCE, ENCODE
    from transformers import AutoTokenizer
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    spelled, never, start = load_table(folder(a) / "spellings.tsv.gz"), held_out(a.data, "hi")[1], time.time()
    banned = banned_words(a.data, "hi")
    lines = list(wiki_lines(a.data, "hi", limit=a.limit or None))
    print(f"{len(lines):,} lines of Wikipedia text", flush=True)
    context, workers = mp.get_context("fork"), a.workers or os.cpu_count()
    step = math.ceil(len(lines) / (workers * 4))
    with context.Pool(workers) as pool:
        parts = pool.starmap(wiki_pieces, [(lines[i:i + step], spelled, never, banned) for i in range(0, len(lines), step)])
    texts = [t for p in parts for t in p]
    random.Random(a.seed).shuffle(texts)
    print(f"{len(texts):,} usable sentences and parts, {sum(len(t.split()) for t in texts) / len(texts):.1f} words each, "
          f"{(time.time() - start) / 60:.1f} min", flush=True)
    SOURCE = Rows(a.data, "hi", spelled, texts, load_counts(a.data, "hi"), a.seed)
    ENCODE = Encoder(AutoTokenizer.from_pretrained(a.model))
    out, size = Path(a.out), a.shard_rows
    out.mkdir(parents=True, exist_ok=True)
    number = math.ceil(a.rows / size)
    with context.Pool(workers) as pool:
        done = [r for r in pool.imap_unordered(make_shard, [(i, a, number, size, out) for i in range(number)])]
    (out / "meta.json").write_text(json.dumps({"shards": number, "rows": sum(r[1] for r in done), "sentences": len(texts)}))
    write_report(sorted(done, key=lambda r: r[0]), out)
    print(f"{number} shards, {sum(r[1] for r in done):,} rows, {(time.time() - start) / 60:.1f} min. First and last mix:",
          min(done, key=lambda r: r[0])[2], max(done, key=lambda r: r[0])[2], flush=True)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["letters", "gemma", "table", "shards"])
    p.add_argument("--data", default="data")
    p.add_argument("--model", default="google/gemma-3-1b-it")
    p.add_argument("--letters", default="data/hi/generated/g/letters.tsv", help="the letter model's spellings")
    p.add_argument("--least", type=int, default=3, help="how often a word must appear in Wikipedia")
    p.add_argument("--batch", type=int, default=1024)
    p.add_argument("--times", type=int, default=8, help="how many spellings to ask for each word")
    p.add_argument("--rows", type=int, default=2_400_000)
    p.add_argument("--shard-rows", type=int, default=50_000)
    p.add_argument("--cut", type=float, default=CUT)
    p.add_argument("--workers", type=int)
    p.add_argument("--seed", type=int, default=13)
    p.add_argument("--limit", type=int, default=0, help="for quick checks: use only this many lines or words")
    p.add_argument("--out", default="outputs/g-data")
    a = p.parse_args(argv)
    {"letters": letters, "gemma": suggest, "table": table, "shards": shards}[a.command](a)


if __name__ == "__main__":
    main()
