"""Extra Roman to Hindi pairs for the LoRA model. The Hindi is real Wikipedia text; our own model writes the Roman side."""
import gzip
import itertools
import random
from collections import Counter
from pathlib import Path

from .data import held_out, known_words, load_sentences, load_words
from .normalize import clean_native, score_view
from .sounds import sounds_alike, word_matches


def is_hindi(word):
    return all("\u0900" <= c <= "\u097f" for c in word)


def wiki_lines(root, lang, limit=400_000):        # None: every line
    """The training part only. Its pages are separate from the pages the test sentences came from."""
    path = next(Path(root, lang, "native_script_wikipedia").glob("*.wiki-filt.train.text.shuf.txt.gz"))
    with gzip.open(path, "rt", encoding="utf-8") as f:
        yield from itertools.islice(f, limit)


def choose(root, lang, lines, count, seed=13):
    """Clean Hindi sentences that each contain a word the model has not seen."""
    bad_words, bad_sentences = held_out(root, lang)
    known = known_words(root, lang)
    texts, seen = {}, Counter()
    for line in lines:
        text = clean_native(line)
        key = score_view(text, "native", "main")
        words = key.split()
        seen.update(set(words))
        if (4 <= len(words) <= 25 and key not in bad_sentences and not bad_words.intersection(words)
                and all(is_hindi(w) or w.isdigit() for w in words) and sum(w.isdigit() for w in words) <= 2):
            texts.setdefault(key, text)
    # A word on fewer than 3 lines may be a typo. A word used 3 times is enough practice.
    order, used, picked = sorted(texts), Counter(), []
    random.Random(seed).shuffle(order)
    for key in order:
        new = {w for w in key.split() if w not in known and not w.isdigit() and seen[w] >= 3}
        if new and any(used[w] < 3 for w in new):
            used.update(new)
            picked.append(texts[key])
            if len(picked) == count:
                break
    return picked


def human_spellings(root, lang):
    """(Hindi word, Roman word) pairs that a person wrote, from the training data."""
    pairs = {(score_view(n, "native", "main"), score_view(r, "roman", "main")) for n, r, _ in load_words(root, lang, "train")}
    for row in load_sentences(root, lang)[0]:
        if row.direction == "n2r":
            a, b = score_view(row.source, "native", "main").split(), score_view(row.target, "roman", "main").split()
            if len(a) == len(b):
                pairs.update((x, y) for x, y in zip(a, b) if word_matches(x, y))
    return pairs


def accept(native, roman, human=frozenset()):
    """Same number of words, and every word is a spelling a person used, or passes both sound checks."""
    a, b = score_view(native, "native", "main").split(), score_view(roman, "roman", "main").split()
    same = lambda x, y: x == y if x.isdigit() else (x, y) in human or (y.isascii() and word_matches(x, y) and sounds_alike(x, y))
    return len(a) == len(b) and all(map(same, a, b))


def load_pairs(root, lang):
    """Accepted (Hindi, Roman) pairs. Stops if any held-out text got in."""
    lines = Path(root, lang, "generated", "pairs.tsv").read_text(encoding="utf-8").splitlines()
    pairs = [tuple(x.split("\t")) for x in lines]
    bad_words, bad_sentences = held_out(root, lang)
    for native, _ in pairs:
        key = score_view(native, "native", "main")
        if key in bad_sentences or bad_words.intersection(key.split()):
            raise ValueError("a generated pair contains held-out text")
    return pairs
