"""A small model that spells single words letter by letter, in both directions. It needs no GPU.

1. Line up the letters of every training pair. For kamal and कमल: k-क, a-(nothing), m-म, a-(nothing), l-ल.
2. Count which letter pair comes after which. The five pairs before it decide how likely the next pair is.
3. To spell a new word, go through its letters from left to right and keep the 150 best partial answers.

This is the "pair n-gram" model that the Dakshina paper uses as its baseline (Roark et al., 2020).
"""
import math
import random
import re
from collections import Counter, defaultdict
from functools import lru_cache
from heapq import nlargest

from .data import load_sentences, load_words
from .normalize import score_view
from .shorten import MORE, shorten
from .sounds import word_matches

ROMAN, HINDI = 0, 1             # the two sides of a letter pair
START, END = ("<", "<"), (">", ">")
MEMORY = 5                      # how many pairs back the model looks
BEAM = 150
HOPELESS = 1e-8                 # drop a partial answer that is this much less likely than the best one


def human_words(root, lang):
    """{(Roman word, Hindi word): how often people wrote it}, from the training word list and training sentences."""
    words = Counter()
    for native, roman, count in load_words(root, lang, "train"):
        words[score_view(roman, "roman", "main"), score_view(native, "native", "main")] += count
    for row in load_sentences(root, lang)[0]:
        roman, native = score_view(row.source, "roman", "main").split(), score_view(row.target, "native", "main").split()
        if row.direction == "r2n" and len(roman) == len(native):
            words.update(zip(roman, native))
    return Counter({(r, n): c for (r, n), c in words.items() if is_pair(r, n) and word_matches(n, r)})


def chat_words(root, lang, seed=13):
    """The same for the LoRA model's shortened spellings, such as "kl" for कल, made from the training sentences."""
    words, rng = Counter(), random.Random(seed)
    for row in load_sentences(root, lang)[0]:
        if row.direction == "r2n":
            roman, native = score_view(row.source, "roman", "main"), score_view(row.target, "native", "main")
            if len(roman.split()) == len(native.split()):
                short = shorten(roman, native, rng, MORE).split()
                words.update((s, n) for s, r, n in zip(short, roman.split(), native.split()) if s != r and is_pair(s, n))
    return words


def is_pair(roman, native):
    return bool(re.fullmatch("[a-z]+", roman) and re.fullmatch("[\u0900-\u0963]+", native))


# 1. Lining up letters

def moves(roman, native, i, j):
    """The last letter pair, if i Roman and j Hindi letters are used: one of each, or only one of them."""
    if i and j:
        yield (roman[i - 1], native[j - 1]), i - 1, j - 1
    if i:
        yield (roman[i - 1], ""), i - 1, j
    if j:
        yield ("", native[j - 1]), i, j - 1


def learn_chances(words, rounds=3, sample=12000, seed=13):
    """How likely each letter pair is. Every round tries all ways to line up each word, and counts each way by its chance."""
    chance = defaultdict(lambda: 1.0)
    some = random.Random(seed).sample(sorted(words), min(sample, len(words)))
    for _ in range(rounds):
        seen = Counter()
        for roman, native in some:
            cells = [(i, j) for i in range(len(roman) + 1) for j in range(len(native) + 1)]
            before = {(0, 0): 1.0}              # total chance of all ways to get to a cell
            for i, j in cells[1:]:
                before[i, j] = sum(chance[p] * before[a, b] for p, a, b in moves(roman, native, i, j))
            after = defaultdict(float, {cells[-1]: 1.0})        # total chance of all ways to go on from it
            for i, j in reversed(cells):
                for p, a, b in moves(roman, native, i, j):
                    way = chance[p] * after[i, j]
                    after[a, b] += way
                    seen[p] += before[a, b] * way / before[cells[-1]]
        total = sum(seen.values())
        chance = defaultdict(lambda: 1e-9, {p: c / total for p, c in seen.items()})
    return chance


def line_up(roman, native, chance):
    """The most likely way to line up one word, as a list of letter pairs."""
    best = {(0, 0): (1.0, None, None)}
    for i in range(len(roman) + 1):
        for j in range(len(native) + 1):
            if i or j:
                best[i, j] = max((chance[p] * best[a, b][0], p, (a, b)) for p, a, b in moves(roman, native, i, j))
    out, cell = [], (len(roman), len(native))
    while cell != (0, 0):
        _, pair, cell = best[cell]
        out.append(pair)
    return out[::-1]


# 2. and 3. Counting and spelling

class Letters:
    def __init__(self, words):
        chance = learn_chances(words)
        self.next = defaultdict(Counter)        # the pairs before -> the pair that follows -> how often
        for (roman, native), count in words.items():
            pairs = [START, *line_up(roman, native, chance), END]
            for n in range(1, len(pairs)):
                for back in range(min(n, MEMORY) + 1):
                    self.next[tuple(pairs[n - back:n])][pairs[n]] += count
        self.total = {before: sum(c.values()) for before, c in self.next.items()}
        self.reads = (defaultdict(list), defaultdict(list))     # for each side: letter -> the pairs that have it there
        for pair in self.next[()]:
            for side in (ROMAN, HINDI):
                self.reads[side][pair[side]].append(pair)
        self.chances = lru_cache(maxsize=400_000)(self._chances)

    def _chances(self, before, letter, side):
        """[(pair, how likely it is)] for every pair that reads this letter, given the pairs before it.

        If a history is rare, the chances of the shorter history count more (Witten-Bell smoothing).
        """
        if before is None:
            return [(p, 1 / len(self.next[()])) for p in self.reads[side][letter]]
        shorter = self.chances(before[1:] if before else None, letter, side)
        seen = self.next.get(before)
        if not seen:
            return shorter
        kinds, total = len(seen), self.total[before]
        return [(p, (seen.get(p, 0) + kinds * c) / (total + kinds)) for p, c in shorter]

    def grow(self, partial, letter, side, only=None):
        """Every partial answer, continued with every pair that reads this letter. Equal answers are added up."""
        out, least = defaultdict(float), HOPELESS * max(partial.values())
        for (before, answer), p in partial.items():
            for pair, c in self.chances(before, letter, side):
                if p * c > least and (only is None or only.startswith(answer + pair[1 - side])):
                    out[(before + (pair,))[-MEMORY:], answer + pair[1 - side]] += p * c
        return dict(nlargest(BEAM, out.items(), key=lambda x: x[1]))

    def add_silent(self, partial, side, only=None):
        """Partial answers may also get one or two letters that the question does not show, such as a silent a."""
        out, new = defaultdict(float, partial), partial
        for _ in range(2):
            new = self.grow(new, "", side, only) if new else {}
            for key, p in new.items():
                out[key] += p
        return dict(nlargest(BEAM, out.items(), key=lambda x: x[1]))

    def spell(self, word, side=ROMAN, most=10, only=None):
        """[(answer, probability)], the best first. side: the script of the question. only: score just this answer."""
        partial = {((START,), ""): 1.0}
        for letter in word:
            partial = self.grow(self.add_silent(partial, side, only), letter, side, only)
            if not partial:
                return []                       # a letter that training never contained
        answers = defaultdict(float)
        for (before, answer), p in self.add_silent(partial, side, only).items():
            answers[answer] += p * dict(self.chances(before, ">", side))[END]
        return nlargest(most, answers.items(), key=lambda x: x[1])

    def fit(self, word, answer, side=ROMAN):
        """How well the letters of this answer fit the question, as a log probability. -50: not at all."""
        return math.log(dict(self.spell(word, side, 1000, only=answer)).get(answer, 0) + math.exp(-50))
