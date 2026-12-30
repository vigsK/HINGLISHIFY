"""Runs the real training script on a tiny random Gemma, so no GPU is needed."""
import json

import pytest
import torch
import transformers

import train as T
from translit.data import Item, Row


def small_recipe(root, lang, seed, number):
    """Sixteen short rows that change on every pass."""
    words = [("kal", "कल"), ("mil", "मिल"), ("rahe", "रहे"), ("hain", "हैं")]
    return [Row("hi", "r2n", "word", r + "a" * number, n) for r, n in words * 4]


@pytest.fixture
def common(tiny, monkeypatch):
    """Options for a run of 6 steps, 2 per pass, with one short validation item per group."""
    monkeypatch.setitem(T.RECIPES, "C", small_recipe)
    items = [Item(f"{d}-{k}", "hi", d, k, *(("kal", ("कल",)) if d == "r2n" else ("कल", ("kal",))), "कल")
             for d in ("r2n", "n2r") for k in ("word", "sent")]
    monkeypatch.setattr(T, "val_items", lambda *x: items)
    return ["--model", tiny, "--check-sents", "1", "--batch", "8", "--max-steps", "6", "--eval-every", "4", "--lr", "1e-3"]


def last_log(folder):
    return [json.loads(x) for x in (folder / "last" / "log.jsonl").read_text().splitlines()]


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


def test_the_defaults_are_run_c():
    a = T.get_args(["--out", "x"])
    assert (a.recipe, a.passes, a.dropout, a.rank, a.lr, a.batch, a.seed) == ("C", 2, 0.1, 32, 2e-4, 64, 13)


def test_a_crash_between_checks_resumes_from_the_last_save(common, tmp_path, monkeypatch):
    common += ["--save-every", "2"]
    uploads, real = [], T.learning_rate
    monkeypatch.setattr(T, "upload", lambda repo, folder: uploads.append(folder.name))
    T.main(common + ["--out", str(tmp_path / "full")])
    assert uploads[:3] == ["last", "best", "last"]      # a save, then a check. 'best' goes first

    def crash(step, *x):
        if step == 3:
            raise RuntimeError("session died")
        return real(step, *x)
    monkeypatch.setattr(T, "learning_rate", crash)
    with pytest.raises(RuntimeError, match="session died"):
        T.main(common + ["--out", str(tmp_path / "cut")])
    monkeypatch.setattr(T, "learning_rate", real)
    (tmp_path / "cut" / "log.jsonl").unlink()           # a new Kaggle session has only the uploaded folders
    T.main(common + ["--out", str(tmp_path / "cut"), "--resume"])
    full, cut = last_log(tmp_path / "full"), last_log(tmp_path / "cut")
    assert [x["step"] for x in cut] == [2, 4, 6] and cut[0]["saved"]
    assert cut[-1]["val_loss"] == pytest.approx(full[-1]["val_loss"], rel=1e-4)


def test_every_pass_gets_fresh_rows(common, tmp_path, monkeypatch):
    seen = []
    monkeypatch.setitem(T.RECIPES, "C", lambda *x: seen.append(x[3]) or small_recipe(*x))
    T.main(common + ["--out", str(tmp_path / "o")])
    assert seen == [0, 1, 2]


def test_overfitting_on_a_few_rows_scores_those_rows(common, tmp_path, monkeypatch):
    asked, real = [], T.generate
    monkeypatch.setattr(T, "generate", lambda model, tok, items, **k: asked.append([i.source for i in items]) or real(model, tok, items, **k))
    T.main(common + ["--overfit", "3", "--max-steps", "1", "--out", str(tmp_path / "o")])
    assert asked == [["kal", "mil", "rahe"]]


def test_early_stopping(common, tmp_path, monkeypatch):
    scores = iter([50.0, 40.0, 41.0, 42.0, 10.0])
    monkeypatch.setattr(T, "mean_cer", lambda items, answers: (next(scores), {}))
    monkeypatch.setattr(T, "generate", lambda model, tok, items, **k: [""] * len(items))
    s = T.main(common + ["--patience", "2", "--max-steps", "20", "--eval-every", "2", "--out", str(tmp_path / "o")])
    assert s == {"step": 8, "best_mean_cer": 40.0, "stopped_early": True}


def test_accuracy_check_uses_plain_attention_and_restores_it(common, tmp_path, monkeypatch):
    used, models, real = [], [], T.generate

    def spy(model, *x, **k):
        models.append(model)
        used.append(model.get_base_model().model.layers[0].self_attn.config._attn_implementation)
        return real(model, *x, **k)
    monkeypatch.setattr(T, "generate", spy)
    T.main(common + ["--max-steps", "1", "--out", str(tmp_path / "o")])
    assert used == ["eager"] and models[0].get_base_model().config._attn_implementation == "sdpa"
