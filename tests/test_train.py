"""Runs the real training script on a tiny random Gemma, so no GPU is needed."""
import json

import pytest

torch = pytest.importorskip("torch")
transformers = pytest.importorskip("transformers")
pytest.importorskip("peft")

import train as T
from translit.data import Row
from translit.generate import first_line, generate


@pytest.fixture(scope="module")
def tiny(tmp_path_factory, tok):
    path = tmp_path_factory.mktemp("tiny")
    torch.manual_seed(0)
    transformers.Gemma3ForCausalLM(transformers.Gemma3TextConfig(
        vocab_size=len(tok), hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=2,
        num_key_value_heads=1, head_dim=16, query_pre_attn_scalar=16, pad_token_id=tok.pad_token_id)).save_pretrained(path)
    tok.save_pretrained(path)
    return str(path)


def test_every_row_is_used_once_per_epoch():
    lengths = [i % 90 + 10 for i in range(1000)]
    batches = T.epoch_batches(lengths, 64, 1)
    assert sorted(i for b in batches for i in b) == list(range(1000))
    assert batches == T.epoch_batches(lengths, 64, 1) != T.epoch_batches(lengths, 64, 2)


def test_micro_batches_respect_the_memory_limit():
    rows = [{"input_ids": [0] * n} for n in (250, 10, 30, 200, 90, 15)]
    pieces = list(T.micro_batches(rows, 256))
    assert sum(map(len, pieces)) == 6
    assert all(len(p) * max(len(r["input_ids"]) for r in p) <= 256 for p in pieces)


def test_learning_rate_shape():
    lrs = [T.learning_rate(s, 1000, 1.0) for s in range(1000)]
    assert lrs[0] < 0.05 and max(lrs) == 1.0 and lrs.index(1.0) in (29, 30) and lrs[-1] < 0.001


def test_answer_loss_matches_the_library(tiny, tok):
    base = transformers.AutoModelForCausalLM.from_pretrained(tiny, dtype=torch.float32)
    model = T.get_peft_model(base, T.LoraConfig(r=4, target_modules=T.LORA_LAYERS, task_type="CAUSAL_LM")).eval()
    rows = [T.encode(tok, Row("hi", "r2n", "word", s, t)) for s, t in [("namaste", "नमस्ते"), ("kal mil rahe", "कल मिल रहे")]]
    ids, mask, labels = T.collate(rows, tok.pad_token_id, "cpu")
    ours = T.answer_loss(model, ids, mask, labels) / T.answer_tokens(rows)
    theirs = model(input_ids=ids, attention_mask=mask, labels=labels).loss
    assert ours.item() == pytest.approx(theirs.item(), rel=1e-4)


def test_resume_gives_the_same_model(tiny, tmp_path):
    common = ["--model", tiny, "--overfit", "96", "--batch", "16", "--max-steps", "8", "--eval-every", "4", "--lr", "1e-3"]
    T.main(common + ["--out", str(tmp_path / "full")])
    T.main(common + ["--out", str(tmp_path / "cut"), "--stop-at", "4"])
    assert json.loads((tmp_path / "cut" / "summary.json").read_text())["step"] == 4
    T.main(common + ["--out", str(tmp_path / "cut"), "--resume"])
    a, b = (json.loads((tmp_path / d / "summary.json").read_text()) for d in ("full", "cut"))
    assert a["step"] == b["step"] == 8
    assert a["best_val_loss"] == pytest.approx(b["best_val_loss"], rel=1e-4)


def test_batching_does_not_change_answers(tiny, tok):
    model = transformers.AutoModelForCausalLM.from_pretrained(tiny, dtype=torch.float32)
    items = [Row("hi", "r2n", "word", s, "") for s in ("kal", "namaste", "mil rahe hain kya")]
    together = generate(model, tok, items, batch_size=3)
    alone = [generate(model, tok, [i], batch_size=1)[0] for i in items]
    # Alone, a short item gets a smaller length limit, so its answer is a prefix.
    assert all(t.startswith(a.rstrip("\ufffd")) for t, a in zip(together, alone))


def test_first_line():
    assert first_line("\n नमस्ते \nThis means hello") == "नमस्ते"
    assert first_line("") == ""
