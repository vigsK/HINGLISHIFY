"""Fine-tune Gemma 3 1B with LoRA for two-way transliteration. The defaults are run C, the final model.

python train.py --out outputs/C
python train.py --out outputs/C --resume        (continue after a break)
python train.py --out outputs/E --recipe E --start-from outputs/C/best --passes 1 --lr 1e-4
python train.py --out outputs/F --recipe F --passes 3 --micro-tokens 4096       (on an A100)
"""
import argparse
import json
import math
import random
import shutil
import time
from dataclasses import replace
from pathlib import Path

import torch
import torch.nn.functional as F
from huggingface_hub import HfApi
from peft import LoraConfig, PeftModel, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

from translit.data import Item, Row, val_items
from translit.generate import generate
from translit.metrics import mean_cer
from translit.normalize import first_line
from translit.prompts import IGNORE, encode
from translit.recipes import PASSES, RECIPES
from translit.shorten import short_items

LORA_LAYERS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
MAX_LEN = 256           # longer rows are left out (66 of 103,666 in run C)
MICRO_TOKENS = 1024     # most tokens on the GPU at once: right for a 16 GB T4


def get_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="google/gemma-3-1b-it")
    p.add_argument("--data", default="data")
    p.add_argument("--out", required=True)
    p.add_argument("--recipe", choices=RECIPES, default="C", help="training data: see translit/recipes.py")
    p.add_argument("--passes", type=int, default=PASSES)
    p.add_argument("--max-steps", type=int, help="default: all the passes")
    p.add_argument("--batch", type=int, default=64)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--rank", type=int, default=32)
    p.add_argument("--dropout", type=float, default=0.1)
    p.add_argument("--seed", type=int, default=13)
    p.add_argument("--eval-every", type=int, help="steps between accuracy checks (default: a quarter of a pass)")
    p.add_argument("--check-sents", type=int, default=100, help="validation sentences per check and direction, with 5 times as many words")
    p.add_argument("--patience", type=int, default=4, help="stop after this many checks in a row without a new best")
    p.add_argument("--micro-tokens", type=int, default=MICRO_TOKENS, help="most tokens on the GPU at once. More is faster on a bigger GPU")
    p.add_argument("--save-every", type=int, help="also save 'last' this often, without scoring")
    p.add_argument("--start-from", help="folder of a trained adapter to continue from, with a new learning rate and new data")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--overfit", type=int, help="sanity check: train on this many rows only, and score those same rows")
    p.add_argument("--hub-repo", help="private Hugging Face repo for checkpoints")
    return p.parse_args(argv)


# Batches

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


def micro_batches(rows, max_tokens=MICRO_TOKENS):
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


# Loss and learning rate

def learning_rate(step, max_steps, peak):
    """Rise for the first 3% of steps, then fall along a cosine to zero."""
    warmup = max(1, round(0.03 * max_steps))
    if step < warmup:
        return peak * (step + 1) / warmup
    return peak * 0.5 * (1 + math.cos(math.pi * (step - warmup) / max(1, max_steps - warmup)))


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


def train_step(model, optimizer, rows, lr, pad, max_tokens=MICRO_TOKENS):
    """One weight update on one batch. Returns the mean loss per answer token."""
    n, loss = answer_tokens(rows), 0.0
    for piece in micro_batches(rows, max_tokens):
        part = answer_loss(model, *collate(piece, pad, model.device)) / n
        part.backward()                         # gradients add up across the pieces
        loss += part.item()
    if not math.isfinite(loss):
        raise RuntimeError(f"loss is {loss}: check the learning rate")
    group = optimizer.param_groups[0]
    group["lr"] = lr
    torch.nn.utils.clip_grad_norm_(group["params"], 1.0)
    optimizer.step()
    optimizer.zero_grad(set_to_none=True)
    return loss


# Validation

@torch.no_grad()
def validation_loss(model, rows, pad):
    model.eval()
    total = sum(answer_loss(model, *collate(piece, pad, model.device)).item() for piece in micro_batches(rows))
    model.train()
    return total / answer_tokens(rows)


def accuracy(model, tok, items):
    """(mean CER of the groups, scores of each group), on generated answers."""
    causal_lm = model.get_base_model()
    usual = causal_lm.config._attn_implementation
    causal_lm.set_attn_implementation("eager")      # the default gives wrong answers in batches on a T4
    try:
        answers = generate(model, tok, items, batch_size=32)
    finally:
        causal_lm.set_attn_implementation(usual)
        model.train()
        torch.cuda.empty_cache()                    # does nothing without a GPU
    mean, groups = mean_cer(items, [first_line(x) for x in answers])
    scores = {f"{g} {m}": round(t[m], 1) for g, t in groups.items() for m in (("exact", "cer") if "word" in g else ("wer", "cer"))}
    return mean, scores


# Checkpoints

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
    pad = tok.pad_token_id
    fits = lambda rows: [e for e in (encode(tok, r) for r in rows) if len(e["input_ids"]) <= MAX_LEN]
    make_rows = lambda number: RECIPES[a.recipe](a.data, "hi", a.seed, number)
    rows = make_rows(0)
    if a.overfit:
        rows = list(dict.fromkeys(rows))[:a.overfit]
        items = check_items = [Item(str(n), r.lang, r.direction, r.kind, r.source, (r.target,), "") for n, r in enumerate(rows)]
    else:
        items = val_items(a.data, "hi", a.seed)
        check_items = [i for d in ("r2n", "n2r") for kind, times in (("word", 5), ("sent", 1))
                       for i in [i for i in items if (i.direction, i.kind) == (d, kind)][:times * a.check_sents]]
        if a.recipe in ("E", "F"):     # a fifth group, or the best model would be chosen on normal spelling only
            check_items += [replace(i, kind="short") for i in short_items(a.data, "hi", a.seed)[:a.check_sents]]
    train, val = fits(rows), fits([Row(i.lang, i.direction, i.kind, i.source, i.refs[0]) for i in items])
    per_pass = math.ceil(len(train) / a.batch)
    max_steps = a.max_steps or a.passes * per_pass
    eval_every = a.eval_every or math.ceil(per_pass / 4)
    print(f"train {len(train)} rows ({len(rows) - len(train)} too long), val {len(val)}, "
          f"{per_pass} steps per pass, {max_steps} steps in all", flush=True)

    # 2. Model: frozen Gemma plus small trainable LoRA matrices
    base = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.float32).to(device)
    state = {"step": 0, "best": float("inf"), "max_steps": max_steps, "bad": 0}
    if a.resume:
        model = PeftModel.from_pretrained(base, out / "last", is_trainable=True)
        state = torch.load(out / "last" / "state.pt", map_location=device)
        assert state["max_steps"] == max_steps, "resume with the same number of steps"
        if not (out / "log.jsonl").exists():        # a new session keeps the earlier history
            shutil.copy(out / "last" / "log.jsonl", out)
        print(f"resumed at step {state['step']}", flush=True)
    elif a.start_from:
        model = PeftModel.from_pretrained(base, a.start_from, is_trainable=True)    # keeps its rank and dropout
    else:
        model = get_peft_model(base, LoraConfig(r=a.rank, lora_alpha=2 * a.rank, lora_dropout=a.dropout,
                                                target_modules=LORA_LAYERS, task_type="CAUSAL_LM"))
    model.print_trainable_parameters()
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=a.lr, weight_decay=0.01)
    if a.resume:
        optimizer.load_state_dict(state["optimizer"])

    def log(**row):
        print(json.dumps(row), flush=True)
        with open(out / "log.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")

    def save_last(step):
        """Everything needed to resume from this step."""
        state.update(step=step, optimizer=optimizer.state_dict())
        save(out / "last", model, state)
        shutil.copy(out / "log.jsonl", out / "last")    # so the history is uploaded too
        upload(a.hub_repo, out / "last")

    def check(step):
        """Score, save, and return True if training should stop early."""
        loss = validation_loss(model, val, pad)
        score, groups = accuracy(model, tok, check_items)
        better = score < state["best"]
        state["bad"] = 0 if better else state["bad"] + 1
        state["best"] = min(score, state["best"])
        log(step=step, val_loss=round(loss, 4), best=round(state["best"], 4), mean_cer=round(score, 2), **groups)
        if better:      # before 'last', so an uploaded 'last' never points to a 'best' that is missing
            shutil.rmtree(out / "best", ignore_errors=True)
            model.save_pretrained(out / "best")
            upload(a.hub_repo, out / "best")
        save_last(step)
        return state["bad"] >= a.patience

    # 3. Training loop
    if a.start_from and not a.resume:
        check(0)                # the score to beat: if training only makes it worse, 'best' stays the starting model
    model.train()
    step, number, stopped, losses, started = 0, 0, False, [], time.time()
    while step < max_steps and not stopped:
        if number and not a.overfit:            # fresh rows for every pass
            train = fits(make_rows(number))
        for batch in epoch_batches([len(e["input_ids"]) for e in train], a.batch, a.seed + number):
            if step >= max_steps or stopped:
                break
            step += 1
            if step <= state["step"]:           # already done before the restart
                continue
            torch.manual_seed(a.seed + step - 1)    # same dropout after a restart
            losses.append(train_step(model, optimizer, [train[i] for i in batch], learning_rate(step - 1, max_steps, a.lr),
                                     pad, a.micro_tokens))
            if step % 25 == 0:
                log(step=step, train_loss=round(sum(losses) / len(losses), 4), minutes=round((time.time() - started) / 60, 1))
                losses = []
            if step == max_steps or step % eval_every == 0:
                stopped = check(step)
            elif a.save_every and step % a.save_every == 0:
                log(step=step, saved=True)
                save_last(step)
        number += 1

    summary = {"step": step, "best_mean_cer": state["best"], "stopped_early": stopped and step < max_steps}
    print(summary, flush=True)
    return summary


if __name__ == "__main__":
    main()
