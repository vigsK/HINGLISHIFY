"""The Extended model's data: all of Dakshina's Wikipedia training text, with simulated Roman spellings.

Real Hindi sentences are easy to find. People's Roman spellings of them are not. So every Hindi word gets a list of likely
spellings (the ones people wrote come first), and each time a sentence is used, every word draws one of them.
Kirov et al. (2024) made training data for this dataset in the same way.

The answer for Roman to Hindi is always real Hindi text. A word from the dev or test word lists is never used,
unless the real training sentences already contain it.
"""
import gzip
import json
import math
import random
import re
from bisect import bisect
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import accumulate
from pathlib import Path

from .data import Row, held_out, load_sentences, load_words
from .everyday import EVERYDAY, human_spellings
from .normalize import clean_native, clean_roman, score_view
from .recipes import vary
from .shorten import MORE, shorten

WORD = re.compile("[\u0900-\u0963\u0970-\u097f]+")      # a run of Hindi letters: no danda, no digits
SHORTEST, LONGEST = 3, 40                               # words in one training sentence
KEEP_FULL_STOP = 0.97                                   # annotators wrote "." for "।" almost every time
CHAT = 0.3                                              # share of simulated Roman to Hindi rows in chat spelling
# Share of each kind of row, for most of the training and for its last part, which has more human-made pairs
MAIN = {"sim r2n": 0.58, "sim n2r": 0.16, "real": 0.05, "word r2n": 0.12, "word n2r": 0.09}
LAST = {"sim r2n": 0.32, "sim n2r": 0.08, "real": 0.28, "word r2n": 0.17, "word n2r": 0.15}
LAST_PART = 0.2
# Every row remembers its group, so that the training can report the loss of each one. "sim": simulated spelling, "chat": short spelling
GROUPS = ["sim r2n", "sim chat r2n", "sim n2r", "real r2n", "real chat r2n", "real n2r", "word r2n", "word n2r"]


def banned_words(root, lang):
    """Dev and test words that the model must not see: all of them, except those in the real training sentences."""
    seen = {n for n, _, _ in load_words(root, lang, "train")}
    for row in load_sentences(root, lang)[0]:
        if row.direction == "n2r":
            seen.update(score_view(row.source, "native", "main").split())
    return held_out(root, lang)[0] - seen


# The spelling table

def mix_spellings(human, models, weights, most=8):
    """One word's spellings: {roman: share}. Every source is a {roman: share} that adds up to 1, or is empty."""
    out = Counter()
    for source, weight in zip((human, *models), weights):
        for roman, share in source.items():
            out[roman] += weight * share
    top = out.most_common(most)
    total = sum(p for _, p in top) or 1
    return {r: p / total for r, p in top}


def shares(scores):
    """[(roman, log probability)] as {roman: share}."""
    if not scores:
        return {}
    best = max(s for _, s in scores)
    values = {r: math.exp(s - best) for r, s in scores}
    total = sum(values.values())
    return {r: v / total for r, v in values.items()}


def build_table(root, lang, letters, gemma, with_human=(0.8, 0.1, 0.1), without=(0.0, 0.4, 0.6)):
    """{word: (how sure we are of the first spelling, {roman: share})}.

    letters and gemma: {word: [(roman, log probability)]}. "human": a person wrote it. "agree": both models give the same
    first answer. "guess": they differ, so the word is used for reading Roman only, never as a Roman answer.
    """
    people, banned, table = human_spellings(root, lang), banned_words(root, lang), {}
    for word in set(letters) | set(people):
        if word in banned or not WORD.fullmatch(word):
            continue
        human = {r: n for r, n in people.get(word, {}).items() if r.isascii() and r.isalpha()}
        human = {r: n / sum(human.values()) for r, n in human.items()}
        a, b = shares(letters.get(word, [])), shares(gemma.get(word, []))
        weights = with_human if human else without
        if not human and not b:                 # only the letter model has an opinion
            weights = (0, 1, 0)
        mixed = mix_spellings(human, (a, b), weights)
        if mixed:
            sure = "human" if human else "agree" if a and b and max(a, key=a.get) == max(b, key=b.get) else "guess"
            table[word] = (sure, mixed)
    return table


def save_table(table, path):
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for word, (sure, options) in sorted(table.items()):
            f.write(f"{word}\t{sure}\t{json.dumps({r: round(p, 4) for r, p in options.items()})}\n")


def load_table(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return {w: (sure, json.loads(options)) for w, sure, options in (line.rstrip("\n").split("\t") for line in f)}


# Sentences

def pieces(line, table, banned=frozenset()):
    """The parts of one line of text that the table can spell. A line without a banned or unknown word stays whole.

    The table has no banned words. But the scoring drops apostrophes, so ओ'ब्रायन is ओब्रायन there: check that form too.
    """
    text = clean_native(line)
    latin = sum(c.isascii() and c.isalpha() for c in text)
    if latin > 0.2 * len(text):
        return []
    parts, part = [], []
    for token in text.split() + [None]:
        if token is not None and all(w in table for w in WORD.findall(token)) and banned.isdisjoint(score_view(token, "native", "main").split()):
            part.append(token)
            if len(part) < LONGEST:
                continue
        whole = len(part) == len(text.split())
        if sum(bool(WORD.search(t)) for t in part) >= (2 if whole else SHORTEST):
            parts.append(" ".join(part))
        part = []
    return parts


class Speller:
    """Draws Roman spellings. Within one sentence, the same word is always spelled the same way."""

    def __init__(self, table):
        self.options = {w: (list(o), list(accumulate(o.values()))) for w, (_, o) in table.items()}
        self.first = {w: max(o, key=o.get) for w, (_, o) in table.items()}

    def draw(self, word, rng):
        romans, up_to = self.options[word]
        return romans[min(bisect(up_to, rng.random() * up_to[-1]), len(romans) - 1)]

    def sentence(self, text, rng=None):
        """With rng: a random spelling of every word. Without: always the most likely one."""
        chosen = {}
        pick = lambda w: chosen.setdefault(w, self.draw(w, rng) if rng else self.first[w])
        return clean_roman(WORD.sub(lambda m: pick(m.group()), text).replace("।", ".").replace("॥", "."))


def without_end(text):
    return text.rstrip("।॥. ") or text


def sim_r2n(text, speller, rng, lang="hi"):
    """One simulated Roman to Hindi row. Some look like chat: short spellings, and no full stop or commas."""
    if len(text.split()) > 8 and rng.random() < 0.2:            # a shorter piece, as long as a chat message
        words = text.split()
        size = rng.randint(3, 8)
        start = rng.randint(0, len(words) - size)
        text = " ".join(words[start:start + size])
    chat = rng.random() < CHAT
    if rng.random() > (0.3 if chat else KEEP_FULL_STOP):
        text = without_end(text)
    if chat and rng.random() < 0.5:
        text = " ".join(text.replace(",", " ").split())
    roman = speller.sentence(text, rng)
    if chat:
        roman = shorten(roman, text, rng, MORE)
    return Row(lang, "r2n", "sent", roman, text, "sim chat r2n" if chat else "sim r2n")


def sure_pieces(text, table):
    """The parts of a sentence whose every spelling was written by a person or agreed on by both models."""
    parts, part = [], []
    for token in text.split() + [None]:
        if token is not None and all(table[w][0] != "guess" for w in WORD.findall(token)):
            part.append(token)
            continue
        if len(part) >= SHORTEST:
            parts.append(" ".join(part))
        part = []
    return parts


class Rows:
    """Draws training rows of every kind. The same seed always gives the same rows."""

    def __init__(self, root, lang, table, texts, counts, seed=13):
        self.root, self.lang, self.table, self.texts, self.seed = root, lang, table, texts, seed
        self.speller, self.never = Speller(table), held_out(root, lang)[1]
        real = load_sentences(root, lang, seed)[0]
        self.real = [r for r in real if r.direction == "r2n"] + real        # Roman to Hindi twice: once in chat spelling
        self.spellings = defaultdict(list)
        for native, roman, _ in load_words(root, lang, "train"):
            self.spellings[native].append(roman)
        self.human = sorted(w for w, (sure, _) in table.items() if sure == "human")
        self.certain = sorted(w for w, (sure, _) in table.items() if sure == "agree")
        self.words = sorted(table)
        self.often = list(accumulate(math.sqrt(counts.get(w, 1)) for w in self.words))

    def one(self, kind, number, rng):
        """One row, or None if this draw is not usable."""
        lang, speller = self.lang, self.speller
        if kind == "sim r2n":
            row = sim_r2n(self.texts[number % len(self.texts)], speller, rng, lang)
        elif kind == "sim n2r":
            parts = sure_pieces(rng.choice(self.texts), self.table)
            if not parts:
                return None
            text = max(parts, key=len)
            row = Row(lang, "n2r", "sent", text, speller.sentence(text), kind)
        elif kind == "real":
            n = rng.randrange(len(self.real))
            row = vary(self.real[n], self.spellings, rng)
            row = replace(row, group=f"real {row.direction}")
            if n < len(self.real) // 3:
                row = Row(lang, "r2n", "sent", shorten(row.source, row.target, rng, MORE), row.target, "real chat r2n")
        elif kind == "word r2n":        # half from the word lists, half from all of Wikipedia, common words more often
            word = rng.choice(self.human) if rng.random() < 0.5 else self.words[bisect(self.often, rng.random() * self.often[-1])]
            return Row(lang, "r2n", "word", speller.draw(word, rng), word, kind)
        else:
            word = rng.choice(self.human if rng.random() < 0.7 else self.certain or self.human)
            return Row(lang, "n2r", "word", word, speller.first[word], kind)
        hindi = row.target if row.direction == "r2n" else row.source
        return None if score_view(hindi, "native", "main") in self.never else row

    def shard(self, index, shards, size):
        """Rows number index x size onwards of the whole training. Late shards are mostly human-made pairs."""
        rng = random.Random(f"{self.seed}-{index}")
        mix = LAST if index >= shards * (1 - LAST_PART) else MAIN
        kinds = rng.choices(list(mix), list(mix.values()), k=size)
        first, rows = int(index * size * MAIN["sim r2n"]), []
        for kind in kinds:
            row = None
            while row is None:
                first += kind == "sim r2n"      # go through the sentences in order, so none is left out
                row = self.one(kind, first, rng)
            rows.append(row)
        return rows


def wiki_pieces(lines, table, never, banned, everyday_copies=2):
    """All usable sentences. Those with words from everyday talk are rare in Wikipedia, so they come more than once."""
    out = []
    for line in lines:
        for text in pieces(line, table, banned):
            if score_view(text, "native", "main") not in never:
                talk = EVERYDAY_RARE.intersection(WORD.findall(text))
                out += [text] * (1 + everyday_copies * bool(talk))
    return out


# Everyday words that Wikipedia rarely uses. मैं, आप and the like are common in quotes and dialogue only.
EVERYDAY_RARE = {w for w in EVERYDAY if w not in set("आप क्या कितना कौन आज रात देर ठीक चल पता दो घर यहाँ यहां वहाँ वहां कुछ बहुत बात सब मत मिल रहा रहे रही चाहिए करो".split())}


def check_rows(rows, root, lang):
    """Stops if a row contains a banned word, or is a held-out sentence. Called on every shard."""
    banned, never = banned_words(root, lang), held_out(root, lang)[1]
    for r in rows:
        hindi = score_view(r.target if r.direction == "r2n" else r.source, "native", "main")
        if banned.intersection(hindi.split()):
            raise ValueError(f"a training row contains a held-out word: {hindi}")
        if r.kind == "sent" and hindi in never:
            raise ValueError(f"a training row is a held-out sentence: {hindi}")


def count_kinds(rows):
    return dict(Counter(f"{r.direction} {r.kind}" for r in rows))


def describe(rows, table):
    """What is in these rows: how many of each group, repeats, unknown letters, the Hindi words, and who spelled them."""
    hindi = Counter(w for r in rows for w in WORD.findall(r.target if r.direction == "r2n" else r.source))
    spelled = Counter()
    for word, count in hindi.items():
        spelled[table[word][0] if word in table else "other"] += count      # "other": only in the real sentences
    return {"rows": Counter(r.group for r in rows), "repeated": len(rows) - len({(r.direction, r.source, r.target) for r in rows}),
            "latin in hindi answer": sum(r.direction == "r2n" and bool(re.search("[a-zA-Z]", r.target)) for r in rows),
            "spelled by": spelled, "words": set(hindi)}


def read_scores(path):
    """{word: [(answer, log probability)]} from lines of: word, answer, score, answer, score, ..."""
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        cells = line.split("\t")
        out[cells[0]] = [(cells[i], float(cells[i + 1])) for i in range(1, len(cells), 2)]
    return out
