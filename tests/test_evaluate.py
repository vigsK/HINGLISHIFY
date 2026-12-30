"""Scoring, the dictionary baseline, and evaluate.py from end to end on a tiny model."""
import json

import pytest

import evaluate
from translit.baselines import build_table, lookup, pick_shots
from translit.data import Item, test_items as get_test_items, val_items
from translit.metrics import distance, interval, score_one, summarise


def item(direction, kind, *refs):
    return Item("x", "hi", direction, kind, "", refs, "")


def test_distance():
    assert distance("kitten", "sitting") == 3
    assert distance("", "abc") == distance("abc", "") == 3
    assert distance("a b c".split(), "a c".split()) == 1


def test_any_listed_romanization_is_correct():
    s = score_one(item("n2r", "word", "zindagi", "jindagi"), "Jindagi")
    assert (s["exact"], s["edits"]) == (1, 0)
    assert score_one(item("n2r", "word", "zindagi", "jindagi"), "jindgi")["edits"] == 1


def test_main_view_ignores_punctuation_but_strict_does_not():
    i = item("r2n", "sent", "कल मिलते हैं।")
    assert score_one(i, "कल मिलते हैं")["word_edits"] == 0
    assert score_one(i, "कल मिलते हैं", "strict")["word_edits"] == 1


def test_vowel_signs_count():
    assert score_one(item("r2n", "word", "की"), "कि")["edits"] == 1


def test_summary_and_interval():
    good, bad = score_one(item("r2n", "sent", "कल मिल"), "कल मिल"), score_one(item("r2n", "sent", "कल मिल"), "कल")
    assert summarise([good, bad])["wer"] == 25 and summarise([good])["cer"] == 0
    assert interval([good] * 5, "wer") == (0, 0)
    assert interval([bad] * 5, "wer", [good] * 5) == (50, 50)


def test_lookup():
    assert lookup("yah xyz hai. ?", {"yah": "यह", "hai": "है"}) == "यह xyz है. ?"


def test_lookup_knows_no_test_word():
    table = build_table("data", "hi", "n2r")
    assert not any(i.source in table for i in get_test_items("data", "hi") if i.kind == "word" and i.direction == "n2r")


def test_perfect_answers_score_perfectly(tmp_path):
    items = val_items("data", "hi")
    (tmp_path / "val-perfect.jsonl").write_text("".join(json.dumps({"id": i.id, "raw": i.refs[-1]}) + "\n" for i in items))
    scores = evaluate.main(["report", "--out", str(tmp_path), "--rounds", "2"])["perfect"]
    for view in ("main", "strict"):
        total = summarise(scores[view])
        assert (total["exact"], total["cer"], total["wer"]) == (100, 0, 0)


def test_a_missing_answer_is_an_error(tmp_path):
    (tmp_path / "val-short.jsonl").write_text("")
    with pytest.raises(KeyError):
        evaluate.main(["report", "--out", str(tmp_path)])


def test_shots_come_from_training_only():
    val = {i.source for i in val_items("data", "hi")}
    shots = pick_shots("data")
    assert all(len(s) == 5 and not any(r.source in val for r in s) for s in shots.values())


def test_unseen_words_in_a_sentence_are_found_even_if_a_word_is_dropped():
    i = Item("x", "hi", "r2n", "sent", "vah shinakht ka mahina hai", ("वह शिनाख्त का महीना है",), "वह शिनाख्त का महीना है")
    known = {"वह", "का", "है"}
    count = lambda answer: (lambda s: (s["word_edits"], s["words"]))(evaluate.unseen_score(i, answer, known))
    assert count("वह शिनाख्त का महीना है") == (0, 2)
    assert count("शिनाख्त का महिना है") == (1, 2)      # the first word is missing, one unseen word is wrong
    assert count("") == (2, 2)


def test_report_has_unseen_words(tmp_path):
    items = val_items("data", "hi")
    (tmp_path / "val-perfect.jsonl").write_text("".join(json.dumps({"id": i.id, "raw": i.refs[0]}) + "\n" for i in items))
    evaluate.main(["report", "--out", str(tmp_path), "--rounds", "2"])
    text = (tmp_path / "val-report.md").read_text()
    assert "| r2n unseen word (393) | perfect | 100.0" in text and "| n2r unseen word (412) | perfect | 100.0" in text
    assert text.count(" inside sentences | perfect | 100.0") == 2


def test_predict_rerank_and_report_run(tiny, tmp_path):
    (tmp_path / "counts.json").write_text(json.dumps({"कल": 5}))
    common = ["--model", tiny, "--out", str(tmp_path), "--limit", "1", "--batch", "2", "--counts", str(tmp_path / "counts.json")]
    for command in ("predict", "candidates", "rerank"):
        evaluate.main([command, "--name", "x", *common])
    evaluate.main(["predict", "--name", "few", "--prompt", "few", *common])
    evaluate.main(["predict", "--name", "dictionary", "--prompt", "dictionary", *common])
    scores = evaluate.main(["report", "--rounds", "5", "--compare", "x-final", "few", *common])
    assert set(scores) == {"x", "x-beam", "x-final", "few", "dictionary"}
    x, final = (evaluate.read_rows(tmp_path / f"val-{n}.jsonl", "raw") for n in ("x", "x-final"))
    assert list(x) == list(final) and len(x) == 4
    assert all(x[i] == final[i] for i in x if "word-r2n" not in i)      # only single Roman to Hindi words may change
