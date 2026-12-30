"""The chat message tests: which spellings count as right, the reports, and one full run on a tiny model."""
import pytest

import chat

TO_HINDI = {"id": "1", "type": "short forms", "typed": "kl mt aa yr", "clean": "kal mat aa yaar",
            "hindi": "कल मत आ यार, हूँ", "also_accept": "हूँ = हूं"}
TO_ROMAN = {"id": "1", "type": "everyday",
            "hindi": "मैं घर में हूँ", "roman": "main ghar mein hoon", "also_accept": "main = mai, mein; mein = men, me; hoon = hu"}


def load(name):
    answer, view, make_items, _ = chat.TESTS[name]
    rows = chat.load_messages(f"chat_messages/{name}.csv", answer, view)
    return rows, make_items(rows)


def test_the_message_files_are_complete():
    rows, items = load("roman_to_hindi")
    assert len({r["typed"] for r in rows}) == 30 and len(items) == 60 and {i.direction for i in items} == {"r2n"}
    assert [i.source for i in items[:2]] == ["kl mil rhe h kya bro, 5 bje?", "kal mil rahe hain kya bro, 5 baje?"]
    rows, items = load("hindi_to_roman")
    assert len({r["hindi"] for r in rows}) == len(items) == 30 and {i.direction for i in items} == {"n2r"}
    assert items[26].source == "कल 5 बजे मिलते हैं"       # Hindi digits become 5


def test_an_accepted_spelling_must_belong_to_a_word_in_the_answer(tmp_path):
    (tmp_path / "m.csv").write_text("id,hindi,also_accept\n1,कल मिलते हैं,गई = गयी\n", encoding="utf-8")
    with pytest.raises(ValueError, match="message 1"):
        chat.load_messages(tmp_path / "m.csv", "hindi", chat.hindi_view)


def test_other_spellings_count_as_right():
    good, bad = chat.score_hindi(TO_HINDI, "कल मत आ यार हूं"), chat.score_hindi(TO_HINDI, "कल मत आ यार हू")
    assert good["exact"] == 1 and good["word_edits"] == 0
    assert bad["exact"] == 0 and bad["word_edits"] == 1 and bad["words"] == 5


def test_short_words_are_counted_apart_from_unchanged_words():
    row = dict(TO_HINDI, hindi="कल मत आ यार", also_accept="")
    # typed: kl, mt and yr are shortened, aa is not. The model drops one word, which must not shift the rest.
    assert chat.word_groups(row, "कल आ यार") == {"shortened": (2, 3), "unchanged": (1, 1)}


def test_messages_with_a_different_number_of_words_are_left_out_of_the_word_groups():
    assert chat.word_groups(dict(TO_HINDI, typed="gn", also_accept=""), "कल") == {"shortened": (0, 0), "unchanged": (0, 0)}


def test_roman_to_hindi_report_adds_up():
    row = dict(TO_HINDI, hindi="कल मत आ यार", also_accept="")
    text = chat.report_hindi([row], {"1-typed": "कल मत आ", "1-clean": "कल मत आ यार"})
    assert "| As typed | 0 of 1 | 25.0 |" in text and "| Clean spelling | 1 of 1 | 0.0 |" in text
    assert "| Shortened when typed | 2 of 3 | 3 of 3 |" in text and "| only clean right | 1 |" in text


def test_usual_spellings_count_as_right():
    for answer in ("main ghar mein hoon", "Main ghar men hun!", "mein ghar me hu", "mai ghar mein hoon"):
        assert chat.word_errors(TO_ROMAN, answer) == 0, answer


def test_wrong_and_missing_words_count():
    assert chat.word_errors(TO_ROMAN, "main ghar mein hai") == 1
    assert chat.word_errors(TO_ROMAN, "main mein hoon") == 1           # a dropped word does not shift the rest
    assert chat.word_errors(TO_ROMAN, "main ghar ghar mein hoon") == 1
    assert chat.word_errors(TO_ROMAN, "main ghar main hoon") == 1      # "main" is listed for मैं, not for में


def test_loose_spelling_keeps_different_words_apart():
    assert chat.loose("theek") == chat.loose("thik") and chat.loose("achchha") == chat.loose("achcha")
    assert chat.loose("kal") != chat.loose("kala") and chat.loose("bat") != chat.loose("bas")


def test_hindi_to_roman_report_adds_up():
    text = chat.report_roman([TO_ROMAN], {"1": "main ghar men hai"})
    assert "| Any usual spelling | 0 of 1 | 25.0 |" in text and "| Only the first listed spelling | 0 of 1 | 50.0 |" in text


def test_chat_runs_on_a_tiny_model(tiny, tmp_path):
    chat.main(["predict", "--model", tiny, "--out", str(tmp_path), "--limit", "2"])
    assert {p.name for p in tmp_path.iterdir()} == {f"{n}.{x}" for n in chat.TESTS for x in ("jsonl", "md")}
    before = (tmp_path / "roman_to_hindi.md").read_text(encoding="utf-8")
    chat.main(["report", "--out", str(tmp_path), "--limit", "2"])           # the saved answers give the same report
    assert (tmp_path / "roman_to_hindi.md").read_text(encoding="utf-8") == before
