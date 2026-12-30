"""Does a Roman word sound like a Hindi word? Two checks, used to filter the generated training pairs."""
import itertools
import re
import unicodedata

from .metrics import distance

# Consonants that people write in similar ways share one letter. Vowels, h, y and nasals are left out,
# because their spelling varies most (hum/ham, sambandh/sanbandh, gayi/gai).
NATIVE = {**dict.fromkeys("कख", "k"), "ग": "g", "घ": "g", "च": "c", "छ": "c", "ज": "j", "झ": "j", **dict.fromkeys("टठतथ", "t"),
          **dict.fromkeys("डढदध", "d"), "प": "p", "फ": "p", "ब": "b", "भ": "b", "र": "r", "ृ": "r", "ल": "l", "ळ": "l", "व": "v",
          **dict.fromkeys("शषस", "s")}
ROMAN = {**dict.fromkeys("kq", "k"), "g": "g", "c": "c", **dict.fromkeys("jz", "j"), "t": "t", "d": "d", **dict.fromkeys("pf", "p"),
         "b": "b", "r": "r", "l": "l", **dict.fromkeys("vw", "v"), "s": "s"}


def consonants(word):
    """A rough consonant outline, the same for both scripts: दरवाज़ा and darwaza both give drvj."""
    out = ""
    for c in unicodedata.normalize("NFD", word.lower().replace("x", "ks")):
        c = NATIVE.get(c) or ROMAN.get(c)
        if c and not out.endswith(c):       # double letters count once
            out += c
    return out


def word_matches(native, roman):
    a, b = consonants(native), consonants(roman)
    return distance(a, b) <= max(len(a), len(b)) / 3


# The second, stricter check also compares vowels, h, y and nasals.
LETTERS = {**{c: v for c, v in NATIVE.items() if c != "ृ"}, **dict.fromkeys("णनङञ", "n"), "म": "m", "य": "y", "ह": "h", "फ": "f"}
SIGNS = {"ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "े": "e", "ै": "e", "ो": "o", "ौ": "o", "ॉ": "o", "ॅ": "e", "ृ": "ri",
         "अ": "a", "आ": "a", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ए": "e", "ऐ": "e", "ओ": "o", "औ": "o", "ऑ": "o", "ऍ": "e", "ऋ": "ri"}
CLOSE = {frozenset(x) for x in ("ei", "ou", "yi", "dr", "nm", "vo", "vu", "vb")}


def native_sounds(word):
    """Extra symbols: N is a nasal mark. A is the unwritten vowel after a consonant.
    O is an A that is often silent (the second one in सड़क + ें), and E is an A at the end of a word."""
    word, out = unicodedata.normalize("NFD", word).replace("\u093c", "").replace("ज्ञ", "गय"), []
    for i, c in enumerate(word):
        if c in LETTERS:
            out.append(LETTERS[c])
            if word[i + 1:i + 2] not in {*"ािीुूेैोौॉॅृ", "\u094d"}:
                out.append("A")
        elif c in "ंँ":
            out.append("N")
        else:
            out += SIGNS.get(c, "")
    if out and out[-1] == "A":
        out[-1] = "E"
    vowel = [x in "aeiouAE" for x in out]
    silent = [i for i in range(2, len(out) - 2) if out[i] == "A" and not vowel[i - 1] and (vowel[i - 2] or out[i - 2] == "N")
              and not vowel[i + 1] and vowel[i + 2] and out[i + 2] != "E"]
    return ["O" if i in silent else x for i, x in enumerate(out)]


def roman_sounds(word):
    """L is a written long aa."""
    word = word.lower().replace("x", "ks").replace("ph", "f")
    word = word.translate(str.maketrans("qwz", "kvj"))
    for pattern, new in ((r"c(?!h)", "k"), (r"(?<=[kgcjtdbs])h+", ""), (r"ee+|ii+", "i"), (r"oo+|uu+", "u"),
                         (r"ai|ei|ay(?=[^aeiou]|$)", "e"), (r"au|ou", "o"), (r"aa+", "L"), (r"(.)\1+", r"\1")):
        word = re.sub(pattern, new, word)
    return list(word)


def sounds_alike(native, roman):
    """Edit distance on sounds. Common spelling choices are free or cheap. At most 10% may differ, and never more than 0.5,
    so that one wrong letter cannot hide in a long word."""
    a, b = native_sounds(native), roman_sounds(roman)

    def drop(i):                                    # a Hindi sound missing from the Roman
        x = a[i]
        if x in "EO" or (x == "N" and i == len(a) - 1):
            return 0
        return 0.6 if x in "AN" else 0.5 if x in "yh" else 1

    def extra(y):                                   # a Roman letter with no Hindi sound
        return 0.25 if y == "a" else 0.5 if y in "yh" else 1

    def swap(x, y):
        if x == y or (x in "AEO" and y == "a") or (x == "a" and y == "L") or (x == "N" and y in "nm"):
            return 0
        if y == "L":
            return 0.6 if x in "AEO" else 1
        return 0.5 if (x in "AEO" and y in "eiou") or frozenset((x, y)) in CLOSE else 1

    row = [0, *itertools.accumulate(map(extra, b))]
    for i, x in enumerate(a):
        diagonal, row[0] = row[0], row[0] + drop(i)
        for j, y in enumerate(b, 1):
            diagonal, row[j] = row[j], min(row[j] + drop(i), row[j - 1] + extra(y), diagonal + swap(x, y))
    return row[-1] <= min(0.5, 0.1 * max(1, min(sum(x not in "AEO" for x in a), len(b))))
