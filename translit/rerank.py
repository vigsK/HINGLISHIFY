"""Choose between the model's top answers for a Roman word, using how often each Hindi word is written.

final score = weight x model share + (1 - weight) x frequency share, as in IndicXlit.
"""
import gzip
import json
import math
import random
from collections import Counter
from pathlib import Path

from .data import val_items, word_items
from .metrics import score_one
from .normalize import score_view
from .pairs import is_hindi

BEAMS = 4                # answers per word
FINAL_WEIGHT = 0.5       # chosen on the tuning words with the final LoRA model, and used for its scores
TUNING_WORDS = 1000
WEIGHTS = [w / 20 for w in range(20, -1, -1)]       # 1.0 (model only) down to 0.0 (frequency only)
clean = lambda s: score_view(s, "native", "main")


def count_words(lines):
    """How often each Hindi word appears. A word seen once may be a typo, so it is left out."""
    seen = Counter(w for line in lines for w in clean(line).split() if is_hindi(w))
    return {w: c for w, c in seen.items() if c > 1}


def load_counts(root, lang, path=None):
    """Counts from Dakshina's Wikipedia training text, saved after the first time."""
    path = Path(path or Path(root, lang, "word_counts.json"))
    if not path.exists():
        text = next(Path(root, lang, "native_script_wikipedia").glob("*.wiki-filt.train.text.shuf.txt.gz"))
        with gzip.open(text, "rt", encoding="utf-8") as f:
            path.write_text(json.dumps(count_words(f), ensure_ascii=False), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def pick(candidates, counts, weight):
    """candidates: [(answer, log probability)], the model's favourite first."""
    top = max(p for _, p in candidates)
    model = [math.exp(p - top) for _, p in candidates]
    often = [counts.get(clean(x), 0) for x, _ in candidates]
    share = lambda values: [v / (sum(values) or 1) for v in values]
    scores = [weight * m + (1 - weight) * f for m, f in zip(share(model), share(often))]
    return candidates[scores.index(max(scores))][0]


def tune_items(root, lang, seed=13):
    """Dev words for choosing the weight. None of them shares a word with validation."""
    val = [i for i in val_items(root, lang, seed) if i.kind == "word"]
    hindi, roman = {w for i in val for w in (i.native, *i.refs)}, {i.source for i in val}
    free = [i for i in word_items(root, lang, "dev") if i.direction == "r2n" and i.source not in roman and not hindi.intersection(i.refs)]
    return random.Random(seed).sample(free, TUNING_WORDS)


def exact(items, answers):
    return 100 * sum(score_one(i, x)["exact"] for i, x in zip(items, answers)) / len(items)


def best_weight(items, candidates, counts):
    """(weight, {weight: percent right}). With a tie, trust the model more."""
    table = {w: exact(items, [pick(c, counts, w) for c in candidates]) for w in WEIGHTS}
    return max(table, key=table.get), table
