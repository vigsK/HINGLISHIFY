"""The LoRA model's extra sentences: everyday Hindi from Dakshina's Wikipedia text, spelled the way people spelled each word.

python -m translit.everyday         (chooses the sentences once, needs no GPU)

The Hindi is real text. Each Roman word is a spelling that a person wrote in Dakshina's training data, so no model is involved.
"""
import random
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from .data import held_out, load_sentences, load_words
from .normalize import clean_native, score_view
from .pairs import wiki_lines
from .sounds import word_matches

# Words that people use when they talk to each other. They are rare in Dakshina's formal training sentences.
EVERYDAY = set("""मैं मुझे मुझसे मेरे मेरी तू तूने तुझे तेरा तेरी तेरे तुम तुम्हें तुम्हारा तुम्हारी आप आपको
हूं क्या क्यों कैसे कैसा कैसी कहाँ कहां कितना कितने किसने कौन कल आज रात बजे जल्दी देर ठीक अच्छा चलो चल बोलो बोल बताओ बता
सुनो देखो करो दो लगता चाहिए पता भाई दोस्त घर यहाँ यहां वहाँ वहां इधर उधर मत सब कुछ बहुत बात मिल रहा रहे रही""".split())
MOST = 15_000           # sentences to keep, enough for three passes
PER_PASS = 5_000
WORD_LIMIT = 600        # stop choosing sentences for an everyday word after this many, so रहा cannot crowd out तुम
RARE_SPELLING = 0.1     # a spelling used less often than this for its word may be a mistake
TOKEN = re.compile(r"([^\s,?!।.]+)([,?!।.]?)")          # a word with at most one plain mark after it


@lru_cache
def human_spellings(root, lang):
    """{Hindi word: {Roman spelling: how many people wrote it}}, from the training data only."""
    seen = defaultdict(Counter)
    for native, roman, count in load_words(root, lang, "train"):
        seen[native][roman] += count
    for row in load_sentences(root, lang)[0]:
        if row.direction == "n2r":
            a, b = score_view(row.source, "native", "main").split(), score_view(row.target, "roman", "main").split()
            if len(a) == len(b):
                for x, y in zip(a, b):
                    if y.isascii() and y.isalpha() and word_matches(x, y):
                        seen[x][y] += 1
    return {w: {r: n for r, n in c.items() if n >= RARE_SPELLING * c.total()} for w, c in seen.items()}


def usable(text, spellings, bad_words, bad_sentences):
    """The words of a short whole sentence that can be spelled and is not held out. Otherwise None."""
    tokens = [TOKEN.fullmatch(t) for t in text.split()]
    if not 3 <= len(tokens) <= 15 or not all(tokens) or not tokens[-1][2]:
        return None
    words = [t[1] for t in tokens]
    if not all(w in spellings or (w.isascii() and w.isdigit()) for w in words):
        return None
    if bad_words.intersection(words) or score_view(text, "native", "main") in bad_sentences:
        return None
    return words


def choose_everyday(root, lang, lines, most=MOST, seed=13):
    """Everyday sentences. The rarest everyday words choose first."""
    spellings, (bad_words, bad_sentences) = human_spellings(root, lang), held_out(root, lang)
    found = {}
    for line in lines:
        text = clean_native(line)
        words = usable(text, spellings, bad_words, bad_sentences)
        if words and EVERYDAY.intersection(words):
            found.setdefault(" ".join(words), (text, EVERYDAY.intersection(words)))
    order = sorted(found)
    random.Random(seed).shuffle(order)
    common, used, picked = Counter(w for _, words in found.values() for w in words), Counter(), {}
    for word in sorted(common, key=lambda w: (common[w], w)):
        for key in order:
            if used[word] >= WORD_LIMIT or len(picked) >= most:
                break
            if key not in picked and word in found[key][1]:
                picked[key] = found[key][0]
                used.update(found[key][1])
    texts = sorted(picked.values())
    random.Random(seed).shuffle(texts)          # so every pass gets a mix
    return texts


def path_of(root, lang):
    return Path(root, lang, "generated", "everyday.txt")


def load_everyday(root, lang):
    """The chosen sentences. Stops if any held-out text got in."""
    path = path_of(root, lang)
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing: run  python -m translit.everyday  first")
    texts = path.read_text(encoding="utf-8").splitlines()
    bad_words, bad_sentences = held_out(root, lang)
    for text in texts:
        key = score_view(text, "native", "main")
        if key in bad_sentences or bad_words.intersection(key.split()):
            raise ValueError("an everyday sentence contains held-out text")
    return texts


def for_pass(texts, number, count=PER_PASS):
    """The next part of the list for every pass, starting again at the end."""
    if len(texts) <= count:
        return texts
    return [texts[(number * count + i) % len(texts)] for i in range(count)]


def romanise(text, spellings, rng):
    """(Roman, Hindi). Common spellings are picked more often. Most full stops go, because chat has none."""
    if text.endswith("।") and rng.random() < 0.7:
        text = text[:-1].rstrip()
    out = []
    for word, mark in (TOKEN.fullmatch(t).groups() for t in text.split()):
        options = spellings.get(word)
        roman = rng.choices(list(options), list(options.values()))[0] if options else word      # digits stay
        out.append(roman + mark.replace("।", "."))
    return " ".join(out), text


def main(root="data", lang="hi"):
    texts = choose_everyday(root, lang, wiki_lines(root, lang, limit=None))
    path = path_of(root, lang)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(t + "\n" for t in texts), encoding="utf-8")
    count = Counter(w for t in load_everyday(root, lang) for w in set(score_view(t, "native", "main").split()) & EVERYDAY)
    print(f"{len(texts):,} everyday sentences in {path}")
    print("sentences with each everyday word:", dict(count.most_common()))
    print("never found:", sorted(EVERYDAY - set(count)))


if __name__ == "__main__":
    main(*sys.argv[1:])
