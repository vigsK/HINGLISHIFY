"""Read Dakshina, build training rows, and keep test data out of them."""
import random
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from .normalize import clean_native, clean_roman, score_view

VAL_SENTENCES = 500      # distinct sentences held out per language
VAL_WORDS = 500          # per direction and language
SENTENCE_REPEATS = 4     # words outnumber sentences about 7 to 1
MAX_MEANINGS = 5         # drop roman strings listed for this many native words or more


@dataclass(frozen=True)
class Row:
    lang: str
    direction: str  # "r2n" roman to native, "n2r" native to roman
    kind: str       # "word" or "sent"
    source: str
    target: str


@dataclass(frozen=True)
class Item:
    id: str
    lang: str
    direction: str
    kind: str
    source: str
    refs: tuple     # every accepted answer
    native: str


def _lines(path):
    return Path(path).read_text(encoding="utf-8").split("\n")[:-1]


def load_words(root, lang, split):
    """[(native, roman, number of annotators)]"""
    rows = (x.split("\t") for x in _lines(f"{root}/{lang}/lexicons/{lang}.translit.sampled.{split}.tsv"))
    return [(clean_native(n), clean_roman(r), int(c)) for n, r, c in rows]


def _sentence_pairs(root, lang, split):
    # Only the split files. The plain "rejoined.tsv" mixes dev and test.
    base = f"{root}/{lang}/romanized/{lang}.romanized.rejoined.{split}"
    native, roman = _lines(f"{base}.native.txt"), _lines(f"{base}.roman.txt")
    assert len(native) == len(roman)
    return [(clean_native(n), clean_roman(r)) for n, r in zip(native, roman)]


def _both_ways(lang, kind, native, roman):
    return [Row(lang, "r2n", kind, roman, native), Row(lang, "n2r", kind, native, roman)]


def word_rows(root, lang):
    """One target per input: the answer most annotators gave (ties: first in the file)."""
    to_native, to_roman = defaultdict(lambda: defaultdict(int)), defaultdict(lambda: defaultdict(int))
    for native, roman, count in load_words(root, lang, "train"):
        to_native[roman][native] += count
        to_roman[native][roman] += count
    rows = [Row(lang, "r2n", "word", r, max(c, key=c.get)) for r, c in to_native.items() if len(c) < MAX_MEANINGS]
    return rows + [Row(lang, "n2r", "word", n, max(c, key=c.get)) for n, c in to_roman.items()]


def load_sentences(root, lang, seed=13):
    """Dev sentences as (train rows, validation rows), without anything that appears in test."""
    native_key = lambda s: score_view(s, "native", "main")
    roman_key = lambda s: score_view(s, "roman", "main")
    test = _sentence_pairs(root, lang, "test")
    test_native, test_roman = {native_key(n) for n, _ in test}, {roman_key(r) for _, r in test}
    pairs = [(n, r) for n, r in _sentence_pairs(root, lang, "dev")
             if native_key(n) not in test_native and roman_key(r) not in test_roman]
    # Choose distinct sentences, so every copy of one lands on the same side.
    held_out = set(random.Random(seed).sample(sorted({native_key(n) for n, _ in pairs}), VAL_SENTENCES))
    train, val = [], []
    for n, r in pairs:
        (val if native_key(n) in held_out else train).extend(_both_ways(lang, "sent", n, r))
    return train, val


def build_train(root, langs, seed=13):
    rows = []
    for lang in langs:
        rows += word_rows(root, lang) + load_sentences(root, lang, seed)[0] * SENTENCE_REPEATS
    random.Random(seed).shuffle(rows)
    return rows


def _word_items(root, lang, split):
    to_native, to_roman = defaultdict(list), defaultdict(list)
    for native, roman, _ in load_words(root, lang, split):
        to_native[roman].append(native)
        to_roman[native].append(roman)
    items = [Item(f"{lang}-{split}-word-r2n-{i}", lang, "r2n", "word", r, tuple(ns), ns[0])
             for i, (r, ns) in enumerate(to_native.items())]
    return items + [Item(f"{lang}-{split}-word-n2r-{i}", lang, "n2r", "word", n, tuple(rs), n)
                    for i, (n, rs) in enumerate(to_roman.items())]


def _sentence_items(rows, split):
    return [Item(f"{r.lang}-{split}-sent-{r.direction}-{i // 2}", r.lang, r.direction, "sent", r.source,
                 (r.target,), r.target if r.direction == "r2n" else r.source) for i, r in enumerate(rows)]


def val_items(root, lang, seed=13):
    words = _word_items(root, lang, "dev")
    picked = []
    for direction in ("r2n", "n2r"):
        picked += random.Random(seed).sample([i for i in words if i.direction == direction], VAL_WORDS)
    return picked + _sentence_items(load_sentences(root, lang, seed)[1], "val")


def test_items(root, lang):
    rows = [row for n, r in _sentence_pairs(root, lang, "test") for row in _both_ways(lang, "sent", n, r)]
    return _word_items(root, lang, "test") + _sentence_items(rows, "test")


def lexicon(root, lang):
    """native word -> every listed romanization. For lenient scoring only, never for training."""
    out = defaultdict(set)
    for split in ("train", "dev", "test"):
        for native, roman, _ in load_words(root, lang, split):
            out[native].add(roman)
    return out


def seen_words(root, lang):
    """Native words that occur in the training sentences."""
    return {w for r in load_sentences(root, lang)[0] if r.direction == "n2r"
            for w in score_view(r.source, "native", "main").split()}
