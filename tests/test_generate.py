"""Generation on a tiny random Gemma."""
import torch

from translit.data import Row
from translit.generate import NoRepeatedMarks, generate, load_model


def test_batching_does_not_change_answers(tiny, tok):
    model = load_model(tiny)[0]
    items = [Row("hi", "r2n", "word", s, "") for s in ("kal", "namaste", "mil rahe hain kya")]
    together = generate(model, tok, items, batch_size=3)
    alone = [generate(model, tok, [i], batch_size=1)[0] for i in items]
    # Alone, a short item gets a smaller length limit, so its answer is a prefix.
    assert all(t.startswith(a.rstrip("\ufffd")) for t, a in zip(together, alone))


def test_no_mark_is_written_twice_in_a_row(tok):
    """Run C once wrote the dot in ढ़ 424 times. The same mark twice in a row is never correct Hindi."""
    block = NoRepeatedMarks(tok)
    one = lambda s: tok.convert_tokens_to_ids(s)
    ids = torch.tensor([[one("a"), one("़")], [one("a"), one("ा")], [one("a"), one("क")]])
    scores = block(ids, torch.zeros(3, len(tok)))
    allowed = lambda row, s: scores[row, one(s)].item() == 0
    assert [allowed(r, "़") for r in range(3)] == [False, True, True]
    assert [allowed(r, "ा") for r in range(3)] == [True, False, True]     # ढ़ा is fine, ढ़़ is not
    assert all(allowed(r, "क") and allowed(r, "a") for r in range(3))


def test_generation_blocks_repeated_marks(tiny, tok, monkeypatch):
    model = load_model(tiny)[0]
    real, nukta = model.lm_head.forward, tok.convert_tokens_to_ids("़")
    def stuck(x):                       # a model that always prefers the dot
        out = real(x).clone()
        out[..., nukta] = 1000
        return out
    monkeypatch.setattr(model.lm_head, "forward", stuck)
    answer = generate(model, tok, [Row("hi", "r2n", "word", "kal", "")])[0]
    assert "़" in answer and "़़" not in answer


def test_beam_answers_are_ordered_by_probability(tiny, tok):
    model = load_model(tiny)[0]
    items = [Row("hi", "r2n", "word", s, "") for s in ("kal", "namaste")]
    found = generate(model, tok, items, batch_size=2, beams=3)
    assert [len(x) for x in found] == [3, 3]
    assert all(a[1] >= b[1] for x in found for a, b in zip(x, x[1:])) and all(p < 0 for x in found for _, p in x)
