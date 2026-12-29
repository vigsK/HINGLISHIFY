"""Counts below were measured on the official Dakshina v1.0 files."""
from collections import Counter

import pytest

from translit.data import (build_train, load_sentences, seen_words, test_items as get_test_items,
                           val_items, word_rows)
from translit.normalize import score_view

ROOT = "data"


def key(s):
    return score_view(s, "native", "main")


def native_side(rows):
    return {key(r.target if r.direction == "r2n" else r.source) for r in rows}


@pytest.mark.parametrize("lang,r2n,n2r", [("hi", 41337, 25000)])
def test_word_row_counts(lang, r2n, n2r):
    c = Counter(r.direction for r in word_rows(ROOT, lang))
    assert (c["r2n"], c["n2r"]) == (r2n, n2r)


def test_most_attested_word_wins():
    target = {r.source: r.target for r in word_rows(ROOT, "hi") if r.direction == "r2n"}
    assert target["kam"] == "कम"  # written 6 times for कम, 4 times for काम


@pytest.mark.parametrize("lang,kept", [("hi", 4947)])
def test_sentences_left_after_overlap_removal(lang, kept):
    train, val = load_sentences(ROOT, lang)
    assert sum(r.direction == "r2n" for r in train + val) == kept
    assert len({key(r.target) for r in val if r.direction == "r2n"}) == 500


@pytest.mark.parametrize("lang,r2n", [("hi", 4442)])
def test_test_item_counts(lang, r2n):
    c = Counter((i.kind, i.direction) for i in get_test_items(ROOT, lang))
    assert c == {("word", "r2n"): r2n, ("word", "n2r"): 2500, ("sent", "r2n"): 5000, ("sent", "n2r"): 5000}


@pytest.mark.parametrize("lang", ["hi"])
def test_no_leakage(lang):
    train, val = load_sentences(ROOT, lang)
    test = get_test_items(ROOT, lang)
    test_native = {key(i.native) for i in test if i.kind == "sent"}
    test_roman = {score_view(i.source, "roman", "main") for i in test if i.kind == "sent" and i.direction == "r2n"}
    train_roman = {score_view(r.source, "roman", "main") for r in train if r.direction == "r2n"}
    assert not native_side(train) & test_native
    assert not train_roman & test_roman
    assert not native_side(train) & native_side(val)
    train_words = {r.source for r in word_rows(ROOT, lang) if r.direction == "n2r"}
    assert not train_words & {i.native for i in test if i.kind == "word" and i.direction == "n2r"}
    val_words = {i.native for i in val_items(ROOT, lang) if i.kind == "word"}
    assert not train_words & val_words


def test_build_train_repeats_sentences_and_is_repeatable():
    rows = build_train(ROOT, ["hi"])
    c = Counter(r.kind for r in rows)
    assert c == {"word": 66337, "sent": len(load_sentences(ROOT, "hi")[0]) * 4}
    assert rows == build_train(ROOT, ["hi"])


def test_validation_and_seen_words():
    c = Counter((i.kind, i.direction) for i in val_items(ROOT, "hi"))
    assert c[("word", "r2n")] == c[("word", "n2r")] == 500
    assert "में" in seen_words(ROOT, "hi")
