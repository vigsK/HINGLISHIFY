"""Exact match, CER and WER. Every answer is cleaned with score_view first."""
import random

from .normalize import score_view


def distance(a, b):
    """Fewest insertions, deletions and substitutions that turn a into b (strings or word lists)."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        diagonal, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            diagonal, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, diagonal + (x != y))
    return row[-1]


def score_one(item, answer, view="main"):
    """Error counts for one answer. With several accepted answers, the closest one counts."""
    side = "native" if item.direction == "r2n" else "roman"
    got = score_view(answer, side, view)
    refs = [score_view(r, side, view) for r in item.refs]
    edits, chars = min(((distance(got, r), len(r)) for r in refs), key=lambda x: x[0] / max(1, x[1]))
    ref = refs[0].split()
    return {"exact": int(got in refs), "edits": edits, "chars": chars,
            "word_edits": distance(got.split(), ref) if item.kind == "sent" else 0,
            "words": len(ref) if item.kind == "sent" else 0}


def summarise(scores):
    """Percentages over the whole group: total errors / total length."""
    total = {k: sum(s[k] for s in scores) for k in scores[0]}
    return {"exact": 100 * total["exact"] / len(scores), "cer": 100 * total["edits"] / max(1, total["chars"]),
            "wer": 100 * total["word_edits"] / total["words"] if total["words"] else None}


def mean_cer(items, answers):
    """Average CER of the four groups, so words and sentences count equally. Lower is better."""
    groups = {}
    for i, x in zip(items, answers):
        groups.setdefault((i.direction, i.kind), []).append(score_one(i, x))
    totals = {f"{d} {k}": summarise(s) for (d, k), s in groups.items()}
    return sum(t["cer"] for t in totals.values()) / len(totals), totals


def interval(scores, metric, other=None, rounds=1000, seed=13):
    """95% bootstrap interval of a metric, or of (scores - other) on the same items."""
    rng, n, values = random.Random(seed), len(scores), []
    for _ in range(rounds):
        pick = [rng.randrange(n) for _ in range(n)]
        value = summarise([scores[i] for i in pick])[metric]
        if value is None:       # nothing to score in this sample, such as no unseen words
            continue
        values.append(value - summarise([other[i] for i in pick])[metric] if other else value)
    values.sort()
    return values[int(0.025 * len(values))], values[max(0, int(0.975 * len(values)) - 1)]
