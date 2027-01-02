"""Score models on validation (default), on validation sentences with shortened spellings (short), or on test.

python evaluate.py predict --name original-few --prompt few
python evaluate.py predict --name extended --model outputs/extended/best
python evaluate.py candidates --name extended --model outputs/extended/best           (top answers for single Roman words)
python evaluate.py rerank --name extended                                             (choose between them with word counts)
python evaluate.py report --compare extended-helpers lora-final                       (needs no GPU)
"""
import argparse
import difflib
import json
import time
from pathlib import Path

from translit.baselines import build_table, instruction_prompt, lookup, pick_shots
from translit.data import known_words, test_items, val_items
from translit.metrics import interval, score_one, summarise
from translit.normalize import first_line, score_view
from translit.rerank import BEAMS, best_weight, exact, load_counts, pick, tune_items
from translit.shorten import short_items

GROUPS = [("r2n", "word"), ("n2r", "word"), ("r2n", "sent"), ("n2r", "sent")]
CHUNK = 256     # answers between progress messages


def get_items(a):
    items = {"val": val_items, "short": short_items, "test": test_items}[a.split](a.data, "hi")
    if a.limit:     # the same number from each of the four groups
        items = [i for g in GROUPS for i in [x for x in items if (x.direction, x.kind) == g][:a.limit]]
    return items


def write_rows(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def read_rows(path, key):
    return {r["id"]: r[key] for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}


# Answers

def in_chunks(a, model, tok, items, **options):
    """Generate for all items, with progress messages."""
    from translit.generate import generate
    out, start = [], time.time()
    for s in range(0, len(items), CHUNK):
        out += generate(model, tok, items[s:s + CHUNK], a.batch, **options)
        print(f"{a.name}: {len(out)} of {len(items)}, {(time.time() - start) / 60:.1f} min", flush=True)
    return out


def predict(a):
    """Save one answer per item."""
    items = get_items(a)
    if a.prompt == "dictionary":
        tables = {d: build_table(a.data, "hi", d) for d in ("r2n", "n2r")}
        raw = [lookup(i.source, tables[i.direction]) for i in items]
    else:
        from translit.generate import generate, load_model
        from translit.prompts import prompt_ids
        model, tok = load_model(a.model, a.adapter)
        make = {"tuned": prompt_ids, "zero": instruction_prompt({}), "few": instruction_prompt(pick_shots(a.data))}[a.prompt]
        raw = in_chunks(a, model, tok, items, make_prompt=make)
        step = max(1, len(items) // 24)         # batches must not change the answers
        alone = generate(model, tok, items[::step], 1, make)
        same = sum(x.strip() == y.strip() for x, y in zip(alone, raw[::step]))
        print(f"{a.name}: batch check, {same} of {len(alone)} answers identical one at a time", flush=True)
    write_rows(Path(a.out) / f"{a.split}-{a.name}.jsonl", [{"id": i.id, "raw": r} for i, r in zip(items, raw)])


def rerank_sets(a):
    """Single Roman words: some to choose the weight on, and the ones to score."""
    words = [i for i in get_items(a) if (i.direction, i.kind) == ("r2n", "word")]
    return {"tune": tune_items(a.data, "hi")[:a.limit or None], a.split: words}


def candidates(a):
    """Save the model's top answers. A separate step, because only this one needs a GPU."""
    from translit.generate import load_model
    model, tok = load_model(a.model, a.adapter)
    for part, items in rerank_sets(a).items():
        found = in_chunks(a, model, tok, items, beams=BEAMS)
        write_rows(Path(a.out) / "candidates" / f"{part}-{a.name}.jsonl",
                   [{"id": i.id, "top": [(first_line(x), p) for x, p in f]} for i, f in zip(items, found)])


def rerank(a):
    """Choose the weight on the tuning words, then use it. Other answers are copied unchanged."""
    out, sets, counts = Path(a.out), rerank_sets(a), load_counts(a.data, "hi", a.counts)
    top = {part: read_rows(out / "candidates" / f"{part}-{a.name}.jsonl", "top") for part in sets}
    tune = [top["tune"][i.id] for i in sets["tune"]]
    weight, table = best_weight(sets["tune"], tune, counts)
    in_top = [max(exact([i], [x]) for x, _ in t) for i, t in zip(sets["tune"], tune)]
    print(f"{a.name}: tuning words right at each model weight:", {w: round(x, 1) for w, x in table.items()})
    print(f"{a.name}: weight {weight}. The right answer is in the top {BEAMS} for {sum(in_top) / len(in_top):.1f}% of tuning words", flush=True)
    base = read_rows(out / f"{a.split}-{a.name}.jsonl", "raw")
    for name, w in (("beam", 1.0), ("final", weight)):        # beam: the same search without word counts
        new = {i: pick(t, counts, w) for i, t in top[a.split].items()}
        write_rows(out / f"{a.split}-{a.name}-{name}.jsonl", [{"id": i, "raw": new.get(i, r)} for i, r in base.items()])
    return weight


# Report

def unseen_score(item, answer, known):
    """Counts for the Hindi words of one sentence that training never contained. Dropped words do not shift the rest."""
    side = "native" if item.direction == "r2n" else "roman"
    hindi, ref = score_view(item.native, "native", "main").split(), score_view(item.refs[0], side, "main").split()
    unseen = {n for n, w in enumerate(hindi) if w not in known} if len(hindi) == len(ref) else set()
    blocks = difflib.SequenceMatcher(None, ref, score_view(answer, side, "main").split(), autojunk=False).get_matching_blocks()
    right = {n for b in blocks for n in range(b.a, b.a + b.size)}
    return {"exact": 0, "edits": 0, "chars": 0, "word_edits": len(unseen - right), "words": len(unseen)}


def score_table(scores, groups, view, rounds):
    lines = ["| Group | Model | Exact | CER | WER |", "|---|---|---|---|---|"]
    for (direction, kind), idx in groups.items():
        for name, s in scores.items():
            part = [s[view][n] for n in idx]
            total, cells = summarise(part), []
            for metric in ("exact", "cer", "wer"):
                lo, hi = interval(part, metric, rounds=rounds) if total[metric] is not None else (0, 0)
                cells.append("-" if total[metric] is None else f"{total[metric]:.1f} ({lo:.1f} to {hi:.1f})")
            lines.append(f"| {direction} {kind} ({len(idx)}) | {name} | " + " | ".join(cells) + " |")
    return lines


def unseen_table(items, answers, groups, known, rounds):
    lines = ["| Group | Model | Right |", "|---|---|---|"]
    for d in ("r2n", "n2r"):
        for name, answer in answers.items():
            part = [unseen_score(items[n], answer[n], known) for n in groups.get((d, "sent"), [])]
            words = sum(s["words"] for s in part)
            if words:
                hi, lo = (100 - x for x in interval(part, "wer", rounds=rounds))
                lines.append(f"| {d} unseen words ({words}) inside sentences | {name} | {100 - summarise(part)['wer']:.1f} ({lo:.1f} to {hi:.1f}) |")
    return lines


def difference_table(x, y, groups, rounds):
    lines = ["| Group | Metric | 95% interval |", "|---|---|---|"]
    for (direction, kind), idx in groups.items():
        for metric in ("exact", "cer") if "word" in kind else ("wer", "cer"):
            lo, hi = interval([x["main"][n] for n in idx], metric, [y["main"][n] for n in idx], rounds)
            lines.append(f"| {direction} {kind} | {metric} | {lo:+.1f} to {hi:+.1f} |")
    return lines


def report(a):
    """Score every saved answer file, and write one report."""
    items, known, scores, answers = get_items(a), known_words(a.data, "hi"), {}, {}
    for path in sorted(Path(a.out).glob(f"{a.split}-*.jsonl")):
        raw, name = read_rows(path, "raw"), path.stem.removeprefix(f"{a.split}-")
        answers[name] = [first_line(raw[i.id]) for i in items]
        scores[name] = {view: [score_one(i, x, view) for i, x in zip(items, answers[name])] for view in ("main", "strict")}
    groups = {g: [n for n, i in enumerate(items) if (i.direction, i.kind) == g] for g in GROUPS}
    for d in ("r2n", "n2r"):        # Hindi words that training never contained
        groups[d, "unseen word"] = [n for n in groups[d, "word"] if score_view(items[n].native, "native", "main") not in known]
    groups = {g: idx for g, idx in groups.items() if idx}

    lines = []
    for view in ("main", "strict"):
        lines += [f"\n## {a.split}, {view} view (%, with 95% interval)\n", *score_table(scores, groups, view, a.rounds)]
    lines += ["\n## Unseen words inside sentences, percent right (95% interval)\n", *unseen_table(items, answers, groups, known, a.rounds)]
    for x, y in a.compare:
        lines += [f"\n## {x} minus {y}, main view (an interval that includes 0 is not a clear difference)\n",
                  *difference_table(scores[x], scores[y], groups, a.rounds)]
    text = "\n".join(lines) + "\n"
    (Path(a.out) / f"{a.split}-report.md").write_text(text, encoding="utf-8")
    print(text)
    return scores


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["predict", "candidates", "rerank", "report"])
    p.add_argument("--name", default="extended")
    p.add_argument("--prompt", choices=["tuned", "zero", "few", "dictionary"], default="tuned")
    p.add_argument("--model", default="google/gemma-3-1b-it")
    p.add_argument("--adapter")
    p.add_argument("--data", default="data")
    p.add_argument("--split", choices=["val", "short", "test"], default="val")
    p.add_argument("--out", default="results/hinglishify-gemma-3-1b-extended")
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--counts", help="word counts file (default: made from the Wikipedia training text)")
    p.add_argument("--limit", type=int, default=0, help="items per group, for a quick check")
    p.add_argument("--rounds", type=int, default=1000)
    p.add_argument("--compare", nargs=2, metavar="NAME", action="append", default=[])
    a = p.parse_args(argv)
    return {"predict": predict, "candidates": candidates, "rerank": rerank, "report": report}[a.command](a)


if __name__ == "__main__":
    main()
