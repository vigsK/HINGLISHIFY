"""Reading and splitting Dakshina. The counts were measured on the official v1.0 files."""
from collections import Counter

from translit.data import known_words, load_sentences, test_items as get_test_items, val_items, word_rows
from translit.normalize import score_view

ROOT = "data"


def key(s):
    return score_view(s, "native", "main")


def native_side(rows):
    return {key(r.target if r.direction == "r2n" else r.source) for r in rows}


def test_word_row_counts():
    c = Counter(r.direction for r in word_rows(ROOT, "hi"))
    assert (c["r2n"], c["n2r"]) == (41337, 25000)


def test_most_attested_word_wins():
    target = {r.source: r.target for r in word_rows(ROOT, "hi") if r.direction == "r2n"}
    assert target["kam"] == "कम"  # written 6 times for कम, 4 times for काम


def test_sentences_left_after_overlap_removal():
    train, val = load_sentences(ROOT, "hi")
    assert sum(r.direction == "r2n" for r in train + val) == 4947
    assert len({key(r.target) for r in val if r.direction == "r2n"}) == 500


def test_test_item_counts():
    c = Counter((i.kind, i.direction) for i in get_test_items(ROOT, "hi"))
    assert c == {("word", "r2n"): 4442, ("word", "n2r"): 2500, ("sent", "r2n"): 5000, ("sent", "n2r"): 5000}


def test_no_leakage():
    train, val = load_sentences(ROOT, "hi")
    test = get_test_items(ROOT, "hi")
    test_native = {key(i.native) for i in test if i.kind == "sent"}
    test_roman = {score_view(i.source, "roman", "main") for i in test if i.kind == "sent" and i.direction == "r2n"}
    train_roman = {score_view(r.source, "roman", "main") for r in train if r.direction == "r2n"}
    assert not native_side(train) & test_native
    assert not train_roman & test_roman
    assert not native_side(train) & native_side(val)
    train_words = {r.source for r in word_rows(ROOT, "hi") if r.direction == "n2r"}
    assert not train_words & {i.native for i in test if i.kind == "word" and i.direction == "n2r"}
    val_words = {i.native for i in val_items(ROOT, "hi") if i.kind == "word"}
    assert not train_words & val_words


def test_validation_and_known_words():
    c = Counter((i.kind, i.direction) for i in val_items(ROOT, "hi"))
    assert c[("word", "r2n")] == c[("word", "n2r")] == 500
    assert "में" in known_words(ROOT, "hi")
