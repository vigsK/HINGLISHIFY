from translit.data import Row
from translit.prompts import encode, prompt_ids, user_text


def test_user_text():
    assert user_text("hi", "r2n", "namaste") == "Roman to Hindi: namaste"
    assert user_text("te", "n2r", "నమస్కారం") == "Telugu to Roman: నమస్కారం"


def test_labels_cover_only_the_answer(tok):
    e = encode(tok, Row("hi", "r2n", "word", "namaste", "नमस्ते"))
    kept = [t for t in e["labels"] if t != -100]
    assert tok.decode(kept) == "नमस्ते<end_of_turn>"
    assert len(e["labels"]) == len(e["input_ids"])
    assert e["input_ids"].count(tok.bos_token_id) == 1


def test_training_and_inference_prompts_match(tok):
    r = Row("hi", "n2r", "word", "नमस्ते", "namaste")
    p = prompt_ids(tok, r.lang, r.direction, r.source)
    assert encode(tok, r)["input_ids"][:len(p)] == p


def test_long_source_is_not_truncated(tok):
    assert tok.decode(prompt_ids(tok, "hi", "r2n", "namaste " * 400)).count("namaste") == 400
