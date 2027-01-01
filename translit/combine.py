"""Three helpers decide together about every word: Gemma, the letter model, and counts of words in Wikipedia.

- Gemma reads the whole sentence. But it sometimes writes a word that does not fit the typed letters, or is not a word.
- The letter model (letters.py) knows which letters can stand for the typed ones, but it does not know any words.
- The counts know which Hindi words exist, and which words often follow each other.

Every possible answer for a word gets points from all three, and the answer with the most points wins.
Roark et al. (2020) and Kirov et al. (2024) combine letters and words in the same way for this dataset.
"""
import gzip
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from .data import held_out
from .letters import HINDI, ROMAN, Letters, chat_words, human_words
from .metrics import distance
from .normalize import clean_native, clean_roman, score_view
from .rerank import load_counts
from .sounds import consonants

# How much the letters, Gemma and the counts matter. Chosen by trying several values on the LoRA model's validation answers.
WEIGHTS = {("r2n", "sent"): (0.5, 0.65, 0.5), ("r2n", "word"): (0.5, 0.65, 0.5), ("n2r", "sent"): (1.0, 0.65, 0.3), ("n2r", "word"): (1.0, 0.65, 0.3)}
BEAM = 24                   # partial sentences to keep
CHOICES = 20                # answers to try for each word
SPECIAL = ("<x>", "<s>", "</s>")     # another word, start and end of a sentence
PIECES = re.compile(r"[a-zà-ÿ'’]+|[\u0900-\u0963\u0970-\u097f\u200c\u200d]+|\d+|[^\w\u0900-\u0963]+|\w")    # words, numbers, and what is between them


FILES = ("spellings.json", "word_counts.json", "word_groups.npz")     # all that the helpers need to answer


def number_groups(groups, number):
    """{("a", "b"): count} as sorted numbers and their counts. Words without a number are 0."""
    added = Counter()
    for words, count in groups.items():
        n = 0
        for w in words:
            n = n * len(number) + number.get(w, 0)
        added[n] += count
    keys = sorted(added)
    return np.array(keys, dtype=np.int64), np.array([added[k] for k in keys], dtype=np.int32)


def count_groups(lines, never):
    """How often pairs and triples of words follow each other. Held-out sentences and groups seen once are left out."""
    two, three = Counter(), Counter()
    for line in lines:
        text = score_view(line, "native", "main")
        if text not in never:
            words = ["<s>", *(w if all("\u0900" <= c <= "\u097f" for c in w) else "<x>" for w in text.split()), "</s>"]
            two.update(zip(words, words[1:]))
            three.update(zip(words, words[1:], words[2:]))
    return [{g: c for g, c in groups.items() if c > 1} for groups in (two, three)]


def make_files(root, lang):
    """The helpers' files in the data folder, from Dakshina's training text. Made once. Counting needs a lot of memory."""
    folder = Path(root, lang)
    counts = load_counts(root, lang)
    if not (folder / "spellings.json").exists():
        pairs = {name: [[r, n, c] for (r, n), c in found.items()] for name, found in
                 (("human", human_words(root, lang)), ("chat", chat_words(root, lang)))}
        (folder / "spellings.json").write_text(json.dumps(pairs, ensure_ascii=False), encoding="utf-8")
    if not (folder / "word_groups.npz").exists():
        text = next((folder / "native_script_wikipedia").glob("*.wiki-filt.train.text.shuf.txt.gz"))
        with gzip.open(text, "rt", encoding="utf-8") as f:
            two, three = count_groups(f, held_out(root, lang)[1])
        number = {w: n for n, w in enumerate([*SPECIAL, *counts])}
        (keys_2, counts_2), (keys_3, counts_3) = number_groups(two, number), number_groups(three, number)
        np.savez_compressed(folder / "word_groups.npz", two=keys_2, two_counts=counts_2, three=keys_3, three_counts=counts_3)
    return folder


class WordCounts:
    """How often words, and pairs and triples of words, appear in Dakshina's Wikipedia training text.

    Every word has a number, so a pair or a triple is one long number: a, or a x V + b, or (a x V + b) x V + c.
    The long numbers are sorted, so finding one takes a few steps, and millions of them need little memory.
    """

    def __init__(self, folder):
        one = json.loads(Path(folder, "word_counts.json").read_text(encoding="utf-8"))
        self.names = [*SPECIAL, *one]
        self.number = {w: n for n, w in enumerate(self.names)}
        self.size, self.total = len(self.names), sum(one.values())
        self.one = np.array([0, 0, 0, *one.values()])
        with np.load(Path(folder, "word_groups.npz")) as z:
            self.two, self.two_counts, self.three, self.three_counts = (z[k] for k in ("two", "two_counts", "three", "three_counts"))
        self.starts = np.bincount(self.two // self.size, self.two_counts, self.size)

    @staticmethod
    def find(keys, counts, wanted):
        """The count of every wanted number, or 0."""
        place = np.minimum(np.searchsorted(keys, wanted), len(keys) - 1)
        return np.where(keys[place] == wanted, counts[place], 0)

    def numbers(self, words):
        return np.array([self.number.get(w, 0) for w in words])

    def alone(self, numbers):
        """How likely each word is anywhere. A word that Wikipedia does not have gets a very small chance."""
        return np.where(numbers == 2, 0.05, (self.one[numbers] + 0.02) / self.total)

    def after(self, a, b, numbers):
        """How likely each word is after the words a and b. If they are rare, the shorter history counts more.

        "<x>" stands for thousands of different words, so its counts say nothing about one unknown word: they are left out.
        """
        pair, known = a * self.size + b, numbers > 0
        two = known * self.find(self.two, self.two_counts, b * self.size + numbers)
        three = known * self.find(self.three, self.three_counts, pair * self.size + numbers)
        chance = (two + 100 * self.alone(numbers)) / (self.starts[b] + 100)
        return (three + 20 * chance) / (self.find(self.two, self.two_counts, pair) + 20)


def line_up_words(source, answer):
    """Gemma's word for every word of the question, or None. If the numbers differ, words with similar consonants meet."""
    if len(source) == len(answer):
        return list(answer)
    cost = lambda a, b: distance(consonants(a), consonants(b)) / max(1, len(consonants(a)), len(consonants(b)))
    best = {(0, 0): (0.0, [])}
    for i in range(len(source) + 1):
        for j in range(len(answer) + 1):
            ways = []
            if i and j:
                total, words = best[i - 1, j - 1]
                ways.append((total + cost(source[i - 1], answer[j - 1]), words + [answer[j - 1]]))
            if i:
                ways.append((best[i - 1, j][0] + 0.6, best[i - 1, j][1] + [None]))
            if j:
                ways.append((best[i, j - 1][0] + 0.6, best[i, j - 1][1]))
            if ways:
                best[i, j] = min(ways, key=lambda x: x[0])
    return best[len(source), len(answer)][1]


class Combiner:
    def __init__(self, folder):
        """folder: the one from make_files, or the model's page with the same three files."""
        pairs = json.loads(Path(folder, "spellings.json").read_text(encoding="utf-8"))
        human, chat = (Counter({(r, n): c for r, n, c in pairs[name]}) for name in ("human", "chat"))
        self.plain = Letters(human)
        self.chatty = Letters(human + Counter({pair: min(count, 3) for pair, count in chat.items()}))
        self.counts = WordCounts(folder)
        self.written, self.spelled = defaultdict(dict), defaultdict(dict)      # the same pairs, found by either side
        for (roman, native), count in human.items():
            self.written[roman][native] = self.spelled[native][roman] = count

    def shares(self, source, guesses, side):
        """For every word of the question: {Gemma's word: how sure Gemma is}. guesses: [(answer, log probability)]."""
        out, top = [defaultdict(float) for _ in source], max(p for _, p in guesses)
        total = sum(math.exp(p - top) for _, p in guesses)
        for answer, p in guesses:
            for n, word in enumerate(line_up_words(source, score_view(answer, side, "main").split())):
                if word:
                    out[n][word] += math.exp(p - top) / total
        return out

    def fits(self, model, word, side, others, most=50):
        """{answer: how well its letters fit the question}: the letter model's own answers, and those of the other helpers."""
        fits = {w: math.log(p) for w, p in model.spell(word, side, most)}
        return fits | {w: model.fit(word, w, side) for w in others if w not in fits}

    def hindi(self, words, guesses, weights):
        """The Hindi words for a list of Roman words."""
        L, G, C = weights
        beam = [(0.0, (1, 1), ())]                  # points, the numbers of the last two words, all words so far
        for word, gemma in zip(words, self.shares(words, guesses, "native")):
            fits = self.fits(self.chatty, word, ROMAN, {*gemma, *self.written.get(word, ())}) or {word: 0.0}
            choices, numbers = list(fits), self.counts.numbers(fits)
            points = np.array([L * fits[w] + G * math.log(gemma.get(w, 0) + 0.01) for w in choices])
            some = np.argsort(-(points + C * np.log(self.counts.alone(numbers))))[:CHOICES]
            new = {}
            for total, (a, b), done in beam:
                chance = self.counts.alone(numbers[some]) if len(words) == 1 else self.counts.after(a, b, numbers[some])
                for n, value in zip(some, total + points[some] + C * np.log(chance)):
                    end = (b, numbers[n], choices[n])
                    if end not in new or value > new[end][0]:
                        new[end] = (value, end[:2], done + (choices[n],))
            beam = sorted(new.values(), key=lambda x: -x[0])[:BEAM]
        finish = lambda x: x[0] + (C * math.log(self.counts.after(*x[1], np.array([2]))[0]) if len(words) > 1 else 0)
        return list(max(beam, key=finish)[2])

    def roman(self, words, guesses, weights):
        """The Roman words for a list of Hindi words. Here the counts are the spellings that people wrote."""
        L, G, C = weights
        out = []
        for word, gemma in zip(words, self.shares(words, guesses, "roman")):
            people = self.spelled.get(word, {})
            fits = self.fits(self.plain, word, HINDI, {*gemma, *people}) or {word: 0.0}
            total = sum(people.values())
            share = lambda r: math.log((people.get(r, 0) + 0.1) / (total + 0.1)) if total else 0
            out.append(max(fits, key=lambda r: L * fits[r] + G * math.log(gemma.get(r, 0) + 0.01) + C * share(r)))
        return out

    def __call__(self, direction, source, guesses, weights=None):
        """The final answer for one question. Punctuation and numbers are copied from the question."""
        source = (clean_roman if direction == "r2n" else clean_native)(source)
        pieces = PIECES.findall(source)
        side = "roman" if direction == "r2n" else "native"
        words = [(n, score_view(p, side, "main")) for n, p in enumerate(pieces)]
        words = [(n, w) for n, w in words if w]
        if not words:
            return source
        weights = weights or WEIGHTS[direction, "word" if len(words) == 1 else "sent"]
        answers = (self.hindi if direction == "r2n" else self.roman)([w for _, w in words], guesses, weights)
        for (n, _), answer in zip(words, answers):
            pieces[n] = answer
        text = "".join(pieces)
        return re.sub(r"(?<=[^\d\s.])\.(?=\s|$)", "।", text) if direction == "r2n" else text.replace("।", ".")
