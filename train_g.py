"""Train Hinglishify-Gemma-3-1B-Extended on the shards made by prepare_g.py.

python train_g.py --shards outputs/g-data --out outputs/G
python train_g.py --shards outputs/g-data --out outputs/G --resume          (continue after a crash)

The LoRA model trained small matrices on about 123,000 rows per pass. This one has millions of rows, so it trains all the layers.
Only the word-piece table stays frozen: it is shared with the output, and pieces that never appear would drift.
"""
import argparse
import json
import math
import queue
import random
import shutil
import threading
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from huggingface_hub import HfApi
from torch.utils.checkpoint import checkpoint
from transformers import AutoModelForCausalLM, AutoTokenizer

from evaluate import unseen_score
from translit.data import known_words, val_items
from translit.generate import generate
from translit.metrics import mean_cer, summarise
from translit.normalize import first_line
from translit.shorten import short_items
from translit.simulate import GROUPS

IGNORE = -100


def get_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="google/gemma-3-1b-it", help="Gemma, or a folder with its weights and tokenizer")
    p.add_argument("--data", default="data")
    p.add_argument("--shards", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--lr", type=float, default=5e-5)
    p.add_argument("--warmup", type=int, default=300, help="steps")
    p.add_argument("--batch-tokens", type=int, default=16384, help="tokens per weight update")
    p.add_argument("--micro-tokens", type=int, default=4096, help="most tokens on the GPU at once")
    p.add_argument("--weight-decay", type=float, default=0.01)
    p.add_argument("--check-every", type=float, default=25, help="minutes between accuracy checks")
    p.add_argument("--check-sents", type=int, default=100)
    p.add_argument("--first-shards", type=int, help="train on this many shards only")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--hub-repo", help="private Hugging Face repo for the log and the best model")
    p.add_argument("--hub-folder", default="G")
    p.add_argument("--seed", type=int, default=13)
    return p.parse_args(argv)


# Batches

def read_shard(path):
    with np.load(path) as z:
        ids, lengths, answers, groups = z["ids"].astype(np.int64), z["lengths"], z["answers"], z["groups"]
    ends = np.cumsum(lengths)
    return [(ids[e - n:e], int(s), int(g)) for e, n, s, g in zip(ends, lengths, answers, groups)]


def token_batches(rows, budget, rng):
    """Rows of similar length go together. Each batch has at most this many tokens, padding included."""
    order = list(range(len(rows)))
    rng.shuffle(order)
    batches, pool = [], 8192
    for i in range(0, len(order), pool):
        batch, longest = [], 0
        for j in sorted(order[i:i + pool], key=lambda j: len(rows[j][0])):
            longest = max(longest, len(rows[j][0]))
            if batch and (len(batch) + 1) * longest > budget:
                batches.append(batch)
                batch, longest = [], len(rows[j][0])
            batch.append(j)
        if batch:
            batches.append(batch)
    rng.shuffle(batches)
    return batches


def collate(rows, pad):
    """Padding goes on the right. No mask is needed: a token only looks left, so it never sees the padding."""
    width = max(len(i) for i, _, _ in rows)
    ids, labels = np.full((len(rows), width), pad), np.full((len(rows), width), IGNORE)
    for n, (i, s, _) in enumerate(rows):
        ids[n, :len(i)] = i
        labels[n, s:len(i)] = i[s:]
    return torch.from_numpy(ids), torch.from_numpy(labels), torch.tensor([g for _, _, g in rows])


def stream(folder, number, budget, micro, pad, seed, skip=0):
    """(rows done so far, [pieces of one batch]) for the whole training, prepared by a background thread."""
    ready, done = queue.Queue(maxsize=64), 0

    def work():
        nonlocal done
        try:
            for index in range(number):
                rows, rng = read_shard(folder / f"{index:04d}.npz"), random.Random(f"{seed}-{index}-order")
                for batch in token_batches(rows, budget, rng):
                    done += len(batch)
                    if done <= skip:
                        continue
                    picked = [rows[j] for j in batch]
                    size = max(1, micro // max(len(i) for i, _, _ in picked))
                    ready.put((done, [collate(picked[k:k + size], pad) for k in range(0, len(picked), size)]))
            ready.put(None)
        except Exception as e:
            ready.put(e)

    threading.Thread(target=work, daemon=True).start()
    while (item := ready.get()) is not None:
        if isinstance(item, Exception):
            raise item
        yield item


# Training

def learning_rate(step, since_start, progress, warmup, peak):
    """Rise during the first steps (also after a restart), then fall in a straight line to zero at the end of the data."""
    return peak * min((since_start + 1) / warmup, 1 - min(1, progress))


def part_loss(hidden, table, targets):
    """The loss of each of these answer tokens, in full precision."""
    with torch.autocast(hidden.device.type, enabled=False):
        return F.cross_entropy(hidden.float() @ table.T, targets, reduction="none")


def answer_loss(model, ids, labels, chunk=1024):
    """The total loss of every row, over its answer tokens. Scores for all 262,144 word pieces need much memory, so 1,024 tokens at a time."""
    hidden = model.model(input_ids=ids, use_cache=False).last_hidden_state[:, :-1]
    labels = labels[:, 1:]                  # position t predicts token t + 1
    keep, table = labels != IGNORE, model.lm_head.weight
    losses = torch.cat([checkpoint(part_loss, h, table, t, use_reentrant=False) for h, t in zip(hidden[keep].split(chunk), labels[keep].split(chunk))])
    row = keep.nonzero()[:, 0]              # which row each answer token belongs to
    return torch.zeros(len(ids), device=losses.device).index_add(0, row, losses)


class DataWatch:
    """What the model is being fed, and how hard each group of rows is for it. It reports and starts again every 50 steps.

    A group whose loss stays high is hard or has bad answers. The rows with the highest loss go to hard_rows.tsv, to read.
    """

    def __init__(self, tok, path, total):
        self.tok, self.path, self.total = tok, path, np.array(total)
        if not path.exists():
            path.write_text("step\tgroup\tloss per token\trow\n")
        self.clear()

    def clear(self):
        self.pieces, self.size, self.waited, self.grads = [], 0, 0.0, []

    def add(self, ids, labels, groups, losses):
        self.pieces.append((ids, (labels != IGNORE).sum(1), groups, losses.detach()))      # the losses stay on the GPU until the report
        self.size += ids.numel()
        self.total += np.bincount(groups.numpy(), minlength=len(GROUPS))

    def report(self, step, pad):
        answers = torch.cat([a for _, a, _, _ in self.pieces]).numpy()
        groups, losses = torch.cat([g for _, _, g, _ in self.pieces]).numpy(), torch.cat([x for *_, x in self.pieces]).float().cpu().numpy()
        rows, tokens = np.bincount(groups, minlength=len(GROUPS)), np.bincount(groups, answers, len(GROUPS))
        loss = np.bincount(groups, losses, len(GROUPS)) / np.maximum(tokens, 1)
        ids = [i for piece, *_ in self.pieces for i in piece]
        mean = losses / np.maximum(answers, 1)
        with open(self.path, "a", encoding="utf-8") as f:
            for n in np.argsort(-mean)[:3]:
                text = self.tok.decode([i for i in ids[n].tolist() if i != pad]).replace("\n", " ").replace("\t", " ")
                f.write(f"{step}\t{GROUPS[groups[n]]}\t{mean[n]:.2f}\t{text}\n")
        named = lambda x, digits: {g: round(float(v), digits) for g, v, r in zip(GROUPS, x, rows) if r}
        grads = torch.stack(self.grads).cpu()
        out = {"loss_by_group": named(loss, 3), "rows_by_group": {g: int(n) for g, n in zip(GROUPS, rows) if n}, "answer_share": named(tokens / tokens.sum(), 3),
               "rows_so_far": {g: int(n) for g, n in zip(GROUPS, self.total)}, "tokens_per_row": round(sum(int((i != pad).sum()) for i, *_ in self.pieces) / len(groups), 1),
               "padding": round(1 - sum(int((i != pad).sum()) for i, *_ in self.pieces) / self.size, 3),
               "grad_norm": round(float(grads.mean()), 2), "grad_norm_max": round(float(grads.max()), 2), "seconds_waiting_for_data": round(self.waited, 1)}
        self.clear()
        return out


def build(name, device):
    """Gemma in full precision. All layers are trained, except the table of word pieces."""
    model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32, attn_implementation="sdpa").to(device)
    model.model.embed_tokens.requires_grad_(False)
    return model


# Checks

def check_items(root, sentences):
    """The same questions as in the LoRA model's checks: 1,000 words, 200 sentences and 100 sentences in chat spelling."""
    items = val_items(root, "hi")
    picked = [i for d in ("r2n", "n2r") for kind, times in (("word", 5), ("sent", 1))
              for i in [i for i in items if (i.direction, i.kind) == (d, kind)][:times * sentences]]
    return picked + [replace(i, kind="short") for i in short_items(root, "hi")[:sentences]]


def accuracy(model, tok, items, known):
    model.set_attn_implementation("eager")         # the default gave wrong answers in batches on a T4
    with torch.autocast("cuda", dtype=torch.bfloat16, enabled=torch.cuda.is_available()):
        answers = [first_line(x) for x in generate(model, tok, items, batch_size=100)]
    model.set_attn_implementation("sdpa")
    model.train()
    mean, groups = mean_cer(items, answers)
    scores = {f"{g} {m}": round(t[m], 1) for g, t in groups.items() for m in (("exact", "cer") if "word" in g else ("wer", "cer"))}
    for d in ("r2n", "n2r"):
        part = [unseen_score(i, x, known) for i, x in zip(items, answers) if (i.direction, i.kind) == (d, "sent")]
        scores[f"{d} unseen in sent"] = round(100 - summarise(part)["wer"], 1) if part and sum(s["words"] for s in part) else None
    return mean, scores


# Saving

def upload(repo, path, target):
    """A network problem must not stop the training."""
    try:
        send, kind = (HfApi().upload_folder, "folder_path") if Path(path).is_dir() else (HfApi().upload_file, "path_or_fileobj")
        send(repo_id=repo, path_in_repo=target, commit_message=f"Extended: {target}", **{kind: str(path)})
    except Exception as e:
        print(f"WARNING upload of {path} failed: {str(e)[:300]}", flush=True)


def save_model(model, tok, folder, state):
    """A normal Hugging Face model in half precision. Written under another name first, so a crash cannot leave half a model."""
    tmp = folder.with_name(folder.name + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    weights = {k: v.detach().to(torch.bfloat16).cpu().contiguous() for k, v in model.state_dict().items() if k != "lm_head.weight"}
    model.save_pretrained(tmp, state_dict=weights)
    tok.save_pretrained(tmp)
    (tmp / "state.json").write_text(json.dumps(state))
    shutil.rmtree(folder, ignore_errors=True)
    tmp.rename(folder)


def main(argv=None):
    a = get_args(argv)
    out, shards, device = Path(a.out), Path(a.shards), "cuda" if torch.cuda.is_available() else "cpu"
    out.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(a.seed)
    meta = json.loads((shards / "meta.json").read_text())
    number = min(meta["shards"], a.first_shards or meta["shards"])
    total = meta["rows"] * number / meta["shards"]
    state, start, saved = {"step": 0, "rows": 0, "best": 1e9, "minutes": 0.0, "groups": [0] * len(GROUPS)}, a.model, None
    if a.resume and (out / "last.pt").exists():             # the same machine: weights and optimizer
        saved = torch.load(out / "last.pt", map_location="cpu", mmap=True)
        state = saved["state"]
    elif a.resume and (out / "best" / "state.json").exists():       # a new machine: the best model from Hugging Face
        start, state = out / "best", json.loads((out / "best" / "state.json").read_text())
    tok = AutoTokenizer.from_pretrained(a.model)
    model = build(start, device)
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=a.lr, weight_decay=a.weight_decay, fused=device == "cuda")
    if saved:
        for p, q in zip(params, saved["params"]):
            p.data.copy_(q)
        optimizer.load_state_dict(saved["optimizer"])
        del saved
    items, known = check_items(a.data, a.check_sents), known_words(a.data, "hi")
    uploads = queue.Queue()

    def uploader():
        while (job := uploads.get()) is not None:
            upload(a.hub_repo, *job)

    thread = threading.Thread(target=uploader, daemon=True)
    thread.start()

    def log(**row):
        print(json.dumps(row), flush=True)
        with open(out / "log.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")

    def send(name):
        if a.hub_repo and (out / name).exists():
            uploads.put((out / name, f"{a.hub_folder}/{name}"))

    def check():
        began = time.time()
        score, groups = accuracy(model, tok, items, known)
        better = score < state["best"]
        state["best"] = round(min(score, state["best"]), 3)
        log(step=state["step"], rows=state["rows"], mean_cer=round(score, 2), best=round(state["best"], 2), **groups)
        torch.save({"params": [p.data for p in params], "optimizer": optimizer.state_dict(), "state": state}, out / "last.tmp")
        (out / "last.tmp").rename(out / "last.pt")
        if better:
            save_model(model, tok, out / "best", state)
            send("best")
        send("log.jsonl")
        print(f"check and save: {(time.time() - began) / 60:.1f} min", flush=True)

    log(start=vars(a) | {"trained_weights": sum(p.numel() for p in params), "rows": int(total), "from_step": state["step"],
                         "device": torch.cuda.get_device_name() if device == "cuda" else "cpu"})
    report = shards / "report.jsonl"
    if report.exists():                     # what prepare_g.py found in the rows
        shutil.copy(report, out / "data_report.jsonl")
        send("data_report.jsonl")
    watch = DataWatch(tok, out / "hard_rows.tsv", state["groups"])
    model.train()
    began, before, first = time.time(), state["minutes"], state["step"]
    checked = logged = time.time()
    loss_sum = answer_sum = tokens = 0
    asked = time.time()
    for rows, pieces in stream(shards, number, a.batch_tokens, a.micro_tokens, tok.pad_token_id, a.seed, state["rows"]):
        watch.waited += time.time() - asked
        answers = sum(int((labels != IGNORE).sum()) for _, labels, _ in pieces)
        for ids, labels, groups in pieces:                  # a batch is too big for the GPU: add up the gradients of its pieces
            with torch.autocast(device, dtype=torch.bfloat16):
                by_row = answer_loss(model, ids.to(device), labels.to(device))
            watch.add(ids, labels, groups, by_row)
            loss = by_row.sum() / answers
            loss.backward()
            loss_sum += loss.detach() * answers
            tokens += ids.numel()
        answer_sum += answers
        lr = learning_rate(state["step"], state["step"] - first, state["rows"] / total, a.warmup, a.lr)
        for group in optimizer.param_groups:
            group["lr"] = lr
        watch.grads.append(torch.nn.utils.clip_grad_norm_(params, 1.0))
        optimizer.step()
        optimizer.zero_grad()
        state.update(step=state["step"] + 1, rows=rows, minutes=before + (time.time() - began) / 60, groups=watch.total.tolist())
        if state["step"] % 50 == 0:
            mean = float(loss_sum) / answer_sum
            if not math.isfinite(mean):
                raise RuntimeError(f"loss is {mean}: check the learning rate")
            log(step=state["step"], rows=rows, train_loss=round(mean, 4), lr=round(lr, 8), tokens_per_second=int(tokens / (time.time() - logged)),
                gpu_gb=round(torch.cuda.max_memory_allocated() / 1e9, 1) if device == "cuda" else 0,
                minutes=round(state["minutes"], 1), minutes_left=round(state["minutes"] / rows * (total - rows)), **watch.report(state["step"], tok.pad_token_id))
            loss_sum = answer_sum = tokens = 0
            logged = time.time()
            if state["step"] % 500 == 0:
                send("log.jsonl")
                send("hard_rows.tsv")
        if time.time() - checked > a.check_every * 60:
            check()
            checked = logged = time.time()
        asked = time.time()
    check()
    send("hard_rows.tsv")
    log(finished=True, step=state["step"], minutes=round(before + (time.time() - began) / 60, 1), best=round(state["best"], 2))
    send("log.jsonl")
    uploads.put(None)
    thread.join()
    return state


if __name__ == "__main__":
    main()
