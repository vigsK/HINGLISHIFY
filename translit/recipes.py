"""The training rows of Hinglishify-Gemma-3-1B-LoRA: lora_rows(data folder, language, seed, pass number), shuffled."""
import random
from collections import Counter, defaultdict

from .data import MAX_MEANINGS, Row, held_out, known_words, load_sentences, load_words, word_rows
from .everyday import for_pass, human_spellings, load_everyday, romanise
from .normalize import clean_roman, score_view
from .pairs import load_pairs
from .shorten import MORE, short_rows

PASSES = 2      # the generated sentences are spread over this many passes


def extra_word_rows(root, lang, seed=13):
    """New words taken from the training sentences. Words in the dev or test lexicons are left out."""
    listed = {n for split in ("train", "dev", "test") for n, _, _ in load_words(root, lang, split)}
    known_roman = {r.source for r in word_rows(root, lang) if r.direction == "r2n"}
    to_native, to_roman = defaultdict(lambda: defaultdict(int)), defaultdict(lambda: defaultdict(int))
    for row in load_sentences(root, lang, seed)[0]:
        if row.direction != "n2r":
            continue
        native, roman = (score_view(s, side, "main").split() for s, side in ((row.source, "native"), (row.target, "roman")))
        if len(native) != len(roman):       # the words cannot be paired up safely
            continue
        for n, r in zip(native, roman):
            if n not in listed and not n.isascii() and r.isascii() and r.isalpha():
                to_native[r][n] += 1
                to_roman[n][r] += 1
    rows = [Row(lang, "n2r", "word", n, max(c, key=c.get)) for n, c in to_roman.items()]
    return rows + [Row(lang, "r2n", "word", r, max(c, key=c.get)) for r, c in to_native.items()
                   if r not in known_roman and len(c) < MAX_MEANINGS]


def vary(row, spellings, rng):
    """A new version of a sentence: half the time a shorter piece, and other listed spellings in roman input."""
    source, target = row.source.split(), row.target.split()
    if len(source) != len(target):
        return row
    if len(source) >= 6 and rng.random() < 0.5:
        size = rng.randint(3, len(source) - 1)
        start = rng.randint(0, len(source) - size)
        source, target = source[start:start + size], target[start:start + size]
    if row.direction == "r2n":              # the answer stays exactly as written
        source = [rng.choice(spellings[t]) if t in spellings and rng.random() < 0.3 else s for s, t in zip(source, target)]
    return Row(row.lang, row.direction, row.kind, " ".join(source), " ".join(target))


def new_word_rows(root, lang, pairs):
    """Single unseen words from the pairs, Roman to Hindi only."""
    known, taken = known_words(root, lang), {r.source for r in word_rows(root, lang) + extra_word_rows(root, lang)}
    to_native = defaultdict(Counter)
    for native, roman in pairs:
        for n, r in zip(score_view(native, "native", "main").split(), score_view(roman, "roman", "main").split()):
            if n not in known and r.isalpha() and r not in taken:
                to_native[r][n] += 1
    return [Row(lang, "r2n", "word", r, c.most_common(1)[0][0]) for r, c in to_native.items() if len(c) == 1]


def _spellings(root, lang):
    """{Hindi word: every Roman spelling listed for training}"""
    out = defaultdict(list)
    for native, roman, _ in load_words(root, lang, "train"):
        out[native].append(roman)
    return out


def base_rows(root, lang, seed=13, number=0):
    """Real words, two versions of each real sentence, and new words and sentences from the generated pairs."""
    rng, rows = random.Random(f"{seed}-{number}"), []
    spellings, banned = _spellings(root, lang), held_out(root, lang)[1]
    sentences, pairs = load_sentences(root, lang, seed)[0], load_pairs(root, lang)

    def version(row):
        """A shortened sentence can happen to equal a short held-out one. Then keep the original."""
        new = vary(row, spellings, rng)
        hindi = new.target if new.direction == "r2n" else new.source
        return row if score_view(hindi, "native", "main") in banned else new

    for r in word_rows(root, lang) + extra_word_rows(root, lang, seed):
        # After the first pass, Hindi to Roman words get any listed spelling. All of them count as correct.
        if number and r.direction == "n2r" and r.source in spellings:
            r = Row(lang, "n2r", "word", r.source, rng.choice(spellings[r.source]))
        rows.append(r)
    rows += [version(r) for r in sentences] if number else sentences
    rows += [version(r) for r in sentences]
    rows += new_word_rows(root, lang, pairs)
    rows += [Row(lang, "r2n", "sent", clean_roman(r), n) for n, r in pairs[number % PASSES::PASSES]]
    rng.shuffle(rows)
    return rows


def lora_rows(root, lang, seed=13, number=0):
    """The base rows and new everyday sentences, plus a shortened copy of every Roman to Hindi sentence."""
    rng, spellings = random.Random(f"{seed}-{number}-everyday"), human_spellings(root, lang)
    rows = base_rows(root, lang, seed, number)
    rows += [Row(lang, "r2n", "sent", *romanise(t, spellings, rng)) for t in for_pass(load_everyday(root, lang), number)]
    rows += short_rows(rows, rng, MORE)
    rng.shuffle(rows)
    return rows
