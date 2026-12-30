"""The command people use to try the model."""
import json

import transliterate as T


def test_the_script_decides_the_direction():
    assert T.direction_of("kal milte hain") == "r2n"
    assert T.direction_of("कल मिलते हैं") == "n2r"
    assert T.direction_of("ok, कल मिलते हैं") == "n2r"      # any Hindi letter


def test_only_single_roman_words_use_word_counts(tiny, monkeypatch):
    asked, real = [], T.generate
    monkeypatch.setattr(T, "generate", lambda *x, **k: asked.append(k.get("beams", 1)) or real(*x, **k))
    model = T.Transliterator(tiny, counts={"कल": 5})
    answers = [model(text) for text in ("kal", "kal mil", "कल")]
    assert asked == [4, 1, 1] and all(isinstance(x, str) for x in answers)


def test_a_common_word_wins(tiny, monkeypatch):
    model = T.Transliterator(tiny, counts={"घूमती": 250})
    monkeypatch.setattr(T, "generate", lambda *x, **k: [[("घुमती", -0.9), ("घूमती", -1.0)]])
    assert model("ghumti") == "घूमती"


def test_command_line(tiny, tmp_path, capsys):
    (tmp_path / "counts.json").write_text(json.dumps({"कल": 5}))
    T.main(["kal", "कल", "--model", tiny, "--adapter", "", "--counts", str(tmp_path / "counts.json")])
    assert len(capsys.readouterr().out.strip().splitlines()) >= 2
