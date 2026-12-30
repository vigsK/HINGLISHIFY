"""All text cleaning. Training, inference and scoring must use these same functions."""
import unicodedata

INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\ufeff"))  # zero-width characters
APOSTROPHES = dict.fromkeys(map(ord, "'’‘`"))


def _tidy(s):
    """One Unicode form (NFC) and single spaces."""
    return " ".join(unicodedata.normalize("NFC", s).split())


def clean_native(s: str) -> str:
    s = unicodedata.normalize("NFC", s).translate(INVISIBLE)
    s = "".join(str(unicodedata.digit(c)) if unicodedata.category(c) == "Nd" else c for c in s)
    return _tidy(s)


def clean_roman(s: str) -> str:
    return _tidy(s.translate(INVISIBLE)).lower()


def score_view(s: str, side: str, view: str) -> str:
    """strict: punctuation, digits and joiners count. main: only the words count."""
    if view == "strict":
        return _tidy(s).lower() if side == "roman" else _tidy(s)
    s = clean_roman(s) if side == "roman" else clean_native(s)
    s = s.translate(APOSTROPHES)
    # Drop by Unicode category. A regex such as [^\w\s] would delete Hindi vowel signs.
    return " ".join("".join(" " if unicodedata.category(c)[0] in "PS" else c for c in s).split())


def first_line(raw):
    """First non-empty line of a model's answer: the only output cleaning, the same for every model."""
    return next((x.strip() for x in raw.splitlines() if x.strip()), "")
