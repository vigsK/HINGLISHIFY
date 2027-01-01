"""Shorten Roman spellings the way people type in chat: "kal mil rahe hain" becomes "kl mil rhe h".

Only the Roman side changes, so the Hindi answer stays exactly as written. Whole sentences only:
a single "h" could be है or हैं, and only the other words can tell.
"""
import random
import re
from dataclasses import replace

from .data import load_sentences, _sentence_items
from .normalize import score_view

# Very common words that people shorten in their own way. All other words follow the rules in drop_letters().
COMMON = {"है": ["h"], "हैं": ["h"], "हूँ": ["hu"], "हूं": ["hu"], "नहीं": ["nhi", "ni"], "में": ["me", "m"], "मैं": ["me", "m"],
          "बहुत": ["bht", "bhot"], "ठीक": ["thik", "tk"], "क्यों": ["kyu"], "के": ["k"]}
# The training data also gets these. They are separate, so the shortened validation set stays the same.
MORE = COMMON | {"बहुत": ["bht", "bhot", "bhut"], "क्यों": ["kyu", "q"], "कुछ": ["kch", "kuch"], "अभी": ["abi", "abhi"], "मुझे": ["mjhe", "mje"],
                 "तुझे": ["tjhe", "tje"], "तुम": ["tm", "tum"], "तुम्हें": ["tmhe", "tumhe"], "हाँ": ["ha", "hn"], "हां": ["ha", "hn"],
                 "यार": ["yr", "yaar"], "और": ["or", "aur"], "भी": ["bi", "b"]}
LONGEST = 7                     # people shorten short, everyday words, not राष्ट्रपति
HOW_MUCH = (0.3, 0.9)           # the share of words to shorten is drawn from this range for every sentence
WORD = re.compile(r"([^a-z]*)([a-z]+)([^a-z]*)")        # a word with the punctuation around it


def drop_letters(roman, hindi, rng):
    """One shorter spelling of a word, or the same word if nothing can go."""
    if not 3 <= len(roman) <= LONGEST:
        return roman
    if hindi[-1] in "ंँ" and re.search("[aeiou]n$", roman) and rng.random() < 0.7:
        roman = roman[:-1]                                              # kahan -> kaha
    for double, single in (("aa", "a"), ("ee", "i"), ("oo", "u")):      # baat -> bat, theek -> thik, doodh -> dudh
        roman = roman.replace(double, single)
    first, middle, last = roman[0], roman[1:-1], roman[-1]
    if rng.random() < 0.15:
        middle = re.sub("[aeiou]", "", middle)                          # any vowel: bahut -> bht
    elif not re.search("[ाआ]", hindi[:-1]) and rng.random() < 0.8:
        middle = middle.replace("a", "")                                # the unwritten a: raha -> rha, but not baat -> bt
    return first + middle + last


def shorten(roman, hindi, rng, common=COMMON):
    """A chat-style version of a Roman sentence. Unchanged if its words cannot be paired with the Hindi words."""
    words, answers = roman.split(), hindi.split()
    if len(words) != len(answers):
        return roman
    share = rng.uniform(*HOW_MUCH)
    for n, (word, answer) in enumerate(zip(words, answers)):
        parts, answer = WORD.fullmatch(word), score_view(answer, "native", "main")
        if parts and answer and rng.random() < share:
            before, core, after = parts.groups()
            core = rng.choice(common[answer]) if answer in common else drop_letters(core, answer, rng)
            words[n] = before + core + after
    return " ".join(words)


def short_rows(rows, rng, common=COMMON):
    """An extra, shortened copy of every Roman to Hindi sentence that can be shortened."""
    copies = [replace(r, source=shorten(r.source, r.target, rng, common)) for r in rows if (r.direction, r.kind) == ("r2n", "sent")]
    originals = set(rows)
    return [r for r in copies if r not in originals]


def short_items(root, lang, seed=13):
    """The held-out validation sentences, Roman to Hindi, with shortened spellings."""
    rng, items = random.Random(f"{seed}-short"), _sentence_items(load_sentences(root, lang, seed)[1], "short")
    return [replace(i, source=shorten(i.source, i.native, rng)) for i in items if i.direction == "r2n"]
