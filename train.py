"""Fine-tune Gemma 3 1B with LoRA for two-way transliteration.

python train.py --max-steps 3178 --out outputs/A
"""
import argparse
import json
import math
import random
import shutil
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from peft import LoraConfig, PeftModel, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

from translit.data import Row, build_train, val_items
from translit.generate import first_line, generate
from translit.prompts import IGNORE, encode

LORA_LAYERS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def get_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="google/gemma-3-1b-it")
    p.add_argument("--data", default="data")
    p.add_argument("--langs", nargs="+", default=["hi"])
    p.add_argument("--out", required=True)
    p.add_argument("--max-steps", type=int, required=True)
    p.add_argument("--batch", type=int, default=64)
    p.add_argument("--micro-tokens", type=int, default=2048, help="most tokens on the GPU at once")
    p.add_argument("--max-len", type=int, default=256)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--rank", type=int, default=32)
    p.add_argument("--dtype", choices=["fp32", "bf16"], default="fp32")
    p.add_argument("--eval-every", type=int, default=500)
    p.add_argument("--max-hours", type=float, default=9)
    p.add_argument("--seed", type=int, default=13)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--stop-at", type=int, help="stop early at this step, to test resuming")
    p.add_argument("--overfit", type=int, help="train on this many rows only, then try to reproduce them")
    p.add_argument("--hub-repo", help="private Hugging Face repo for checkpoints")
    return p.parse_args(argv)


def learning_rate(step, max_steps, peak):
    """Rise for the first 3% of steps, then fall along a cosine to zero."""
    warmup = max(1, round(0.03 * max_steps))
    if step < warmup:
        return peak * (step + 1) / warmup
    return peak * 0.5 * (1 + math.cos(math.pi * (step - warmup) / max(1, max_steps - warmup)))


def epoch_batches(lengths, batch, seed):
    """Batches of row numbers. Rows of similar length go together, to waste less padding."""
    rng, order = random.Random(seed), list(range(len(lengths)))
    rng.shuffle(order)
    batches = []
    for i in range(0, len(order), batch * 50):
        pool = sorted(order[i:i + batch * 50], key=lambda j: lengths[j])
        batches += [pool[k:k + batch] for k in range(0, len(pool), batch)]
    rng.shuffle(batches)
    return batches


def micro_batches(rows, max_tokens):
    """Split one batch into pieces that fit in GPU memory (rows x longest row <= max_tokens)."""
    piece = []
    for r in sorted(rows, key=lambda r: len(r["input_ids"])):
        if piece and (len(piece) + 1) * len(r["input_ids"]) > max_tokens:
            yield piece
            piece = []
        piece.append(r)
    if piece:
        yield piece


def collate(rows, pad, device):
    width = max(len(r["input_ids"]) for r in rows)
    fill = lambda key, value: torch.tensor([r[key] + [value] * (width - len(r[key])) for r in rows], device=device)
    mask = torch.tensor([[1] * len(r["input_ids"]) + [0] * (width - len(r["input_ids"])) for r in rows], device=device)
    return fill("input_ids", pad), mask, fill("labels", IGNORE)


def answer_loss(model, ids, mask, labels):
    """Total loss over answer tokens.

    Each position gets 262,144 scores, so we score only the answer positions to save memory.
    """
    causal_lm = model.get_base_model()
    hidden = causal_lm.model(input_ids=ids, attention_mask=mask, use_cache=False).last_hidden_state
    labels = labels[:, 1:]                      # position t predicts token t + 1
    keep = labels != IGNORE
    scores = causal_lm.lm_head(hidden[:, :-1][keep])
    return F.cross_entropy(scores.float(), labels[keep], reduction="sum")


def answer_tokens(rows):
    return sum(x != IGNORE for r in rows for x in r["labels"])


def save(folder, model, state):
    """Write to a temporary folder first, so a crash cannot leave half a checkpoint."""
    tmp = folder.with_name(folder.name + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    model.save_pretrained(tmp)
    torch.save(state, tmp / "state.pt")
    shutil.rmtree(folder, ignore_errors=True)
    tmp.rename(folder)


def upload(repo, folder):
    if not repo:
        return
    from huggingface_hub import HfApi
    try:
        api = HfApi()
        api.create_repo(repo, private=True, exist_ok=True)
        api.upload_folder(repo_id=repo, folder_path=str(folder), path_in_repo=f"{folder.parent.name}/{folder.name}")
        print(f"uploaded {folder} to {repo}", flush=True)
    except Exception as e:  # a network problem must not end the training run
        print(f"WARNING upload failed: {e}", flush=True)


def main(argv=None):
    a = get_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.manual_seed(a.seed)

    # 1. Data
    tok = AutoTokenizer.from_pretrained(a.model)
    train_rows = build_train(a.data, a.langs, a.seed)
    items = [i for lang in a.langs for i in val_items(a.data, lang, a.seed)]
    val_rows = [Row(i.lang, i.direction, i.kind, i.source, i.refs[0]) for i in items]
    if a.overfit:
        train_rows = val_rows = list(dict.fromkeys(train_rows))[:a.overfit]
    fits = lambda rows: [e for e in (encode(tok, r) for r in rows) if len(e["input_ids"]) <= a.max_len]
    train, val = fits(train_rows), fits(val_rows)
    lengths = [len(e["input_ids"]) for e in train]
    print(f"train {len(train)} rows ({len(train_rows) - len(train)} too long), val {len(val)}, "
          f"{math.ceil(len(train) / a.batch)} steps per epoch", flush=True)

    # 2. Model: frozen Gemma plus small trainable LoRA matrices
    base = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.float32).to(device)
    state = {"step": 0, "best": float("inf"), "max_steps": a.max_steps}
    if a.resume:
        model = PeftModel.from_pretrained(base, out / "last", is_trainable=True)
        state = torch.load(out / "last" / "state.pt", map_location=device)
        assert state["max_steps"] == a.max_steps, "resume with the same --max-steps"
        print(f"resumed at step {state['step']}", flush=True)
    else:
        model = get_peft_model(base, LoraConfig(r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.05,
                                                target_modules=LORA_LAYERS, task_type="CAUSAL_LM"))
    model.print_trainable_parameters()
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=a.lr, weight_decay=0.01)
    if a.resume:
        optimizer.load_state_dict(state["optimizer"])
    precision = lambda: torch.autocast(device, dtype=torch.bfloat16, enabled=a.dtype == "bf16")

    @torch.no_grad()
    def validate():
        model.eval()
        total = 0.0
        for piece in micro_batches(val, a.micro_tokens):
            with precision():
                total += answer_loss(model, *collate(piece, tok.pad_token_id, device)).item()
        model.train()
        return total / answer_tokens(val)

    def checkpoint(step):
        loss = validate()
        better = loss < state["best"]
        state.update(step=step, best=min(loss, state["best"]), optimizer=optimizer.state_dict())
        save(out / "last", model, state)
        upload(a.hub_repo, out / "last")
        if better:
            shutil.rmtree(out / "best", ignore_errors=True)
            model.save_pretrained(out / "best")
            upload(a.hub_repo, out / "best")
        log(step=step, val_loss=round(loss, 4), best=round(state["best"], 4))

    def log(**row):
        print(json.dumps(row), flush=True)
        with open(out / "log.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")

    # 3. Training loop
    model.train()
    started, step, step_times, recent = time.time(), 0, [], []
    end = min(a.max_steps, a.stop_at or a.max_steps)
    epoch = 0
    while step < end:
        for batch in epoch_batches(lengths, a.batch, a.seed + epoch):
            if step >= end:
                break
            if step < state["step"]:            # already done before the restart
                step += 1
                continue
            tick = time.time()
            torch.manual_seed(a.seed + step)    # same dropout after a restart
            rows = [train[i] for i in batch]
            n = answer_tokens(rows)
            loss = 0.0
            for piece in micro_batches(rows, a.micro_tokens):
                with precision():
                    part = answer_loss(model, *collate(piece, tok.pad_token_id, device)) / n
                part.backward()                 # gradients add up across the pieces
                loss += part.item()
            if not math.isfinite(loss):
                raise RuntimeError(f"loss is {loss} at step {step}: check the number format and learning rate")
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            for group in optimizer.param_groups:
                group["lr"] = learning_rate(step, a.max_steps, a.lr)
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
            step += 1
            step_times.append(time.time() - tick)
            recent.append(loss)
            if step % 25 == 0:
                log(step=step, train_loss=round(sum(recent) / len(recent), 4), sec_per_step=round(sum(step_times[-25:]) / 25, 3))
                recent = []
            if step % a.eval_every == 0 and step < end:
                checkpoint(step)
            if time.time() - started > a.max_hours * 3600:
                print("time limit reached", flush=True)
                end = step
        epoch += 1
    checkpoint(step)

    # 4. Summary, read by the notebook
    timed = step_times[5:] or step_times or [0]
    summary = {"step": step, "sec_per_step": sum(timed) / len(timed), "best_val_loss": state["best"], "dtype": a.dtype,
               "peak_gb": torch.cuda.max_memory_allocated() / 1e9 if device == "cuda" else 0}
    if a.overfit:
        with precision():
            answers = generate(model, tok, train_rows)
        summary["reproduced"] = sum(first_line(x) == r.target for x, r in zip(answers, train_rows))
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(summary, flush=True)
    return summary


if __name__ == "__main__":
    main()
