"""Make the LoRA model's extra Roman to Hindi pairs, in three steps. The result is already in data/hi/generated/pairs.tsv.

python make_pairs.py choose --count 26000                                       (real Hindi sentences with new words)
python make_pairs.py romanise --adapter EARLIER_LORA --shard 0 --shards 2     (and --shard 1 on a second GPU)
python make_pairs.py finish                                                     (filter, and write 100 pairs to review)
"""
import argparse
import csv
import json
import random
from pathlib import Path

from translit.data import Row, known_words
from translit.normalize import clean_roman, first_line, score_view
from translit.pairs import accept, choose, human_spellings, load_pairs, wiki_lines
from translit.recipes import new_word_rows

CHUNK = 512     # sentences between saves


def choose_sentences(a, folder):
    texts = choose(a.data, "hi", wiki_lines(a.data, "hi"), a.count, a.seed)
    (folder / "chosen.json").write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")
    print(f"chose {len(texts)} sentences, for example:", *texts[:5], sep="\n", flush=True)


def romanise(a, folder):
    """Our own model writes the Roman side. Continues after a break."""
    from translit.generate import generate, load_model
    out = folder / f"shard-{a.shard}.jsonl"
    done = len(out.read_text(encoding="utf-8").splitlines()) if out.exists() else 0
    texts = json.loads((folder / "chosen.json").read_text(encoding="utf-8"))[a.shard::a.shards]
    model, tok = load_model(a.model, a.adapter)
    for s in range(done, len(texts), CHUNK):
        part = texts[s:s + CHUNK]
        answers = generate(model, tok, [Row("hi", "n2r", "sent", t, "") for t in part], a.batch)
        with open(out, "a", encoding="utf-8") as f:
            f.writelines(json.dumps([t, first_line(x)], ensure_ascii=False) + "\n" for t, x in zip(part, answers))
        print(f"shard {a.shard}: {s + len(part)} of {len(texts)}", flush=True)


def finish(a, folder):
    """Keep the pairs that pass the filter, and write a random sample for a person to read."""
    made = [json.loads(x) for p in sorted(folder.glob("shard-*.jsonl")) for x in p.read_text(encoding="utf-8").splitlines()]
    random.Random(a.seed).shuffle(made)
    human, known = human_spellings(a.data, "hi"), known_words(a.data, "hi")
    good = [(n, clean_roman(r)) for n, r in made if "\t" not in r and accept(n, r, human)]
    (folder / "pairs.tsv").write_text("".join(f"{n}\t{r}\n" for n, r in good), encoding="utf-8")
    assert load_pairs(a.data, "hi") == good
    with open(folder / "review.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ok (y/n)", "roman (made by our model)", "hindi (real text)", "new words"])
        for n, r in good[:100]:         # already shuffled, so this is a random sample
            w.writerow(["", r, n, " ".join(x for x in score_view(n, "native", "main").split() if x not in known and not x.isdigit())])
    stats = {"made": len(made), "kept": len(good), "kept_percent": round(100 * len(good) / max(1, len(made)), 1),
             "new_words": len(new_word_rows(a.data, "hi", good))}
    print(stats, flush=True)
    return stats


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["choose", "romanise", "finish"])
    p.add_argument("--data", default="data")
    p.add_argument("--count", type=int, default=26000)
    p.add_argument("--model", default="google/gemma-3-1b-it")
    p.add_argument("--adapter")
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--seed", type=int, default=13)
    a = p.parse_args(argv)
    folder = Path(a.data, "hi", "generated")
    folder.mkdir(parents=True, exist_ok=True)
    return {"choose": choose_sentences, "romanise": romanise, "finish": finish}[a.command](a, folder)


if __name__ == "__main__":
    main()
