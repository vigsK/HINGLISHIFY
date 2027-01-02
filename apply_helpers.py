"""Let the letter model and the word counts (translit/combine.py) improve a model's saved answers. Needs no GPU.

python apply_helpers.py --name extended --split val --out results/hinglishify-gemma-3-1b-extended

Reads {split}-{name}.jsonl, and the top answers for single Roman words if they were saved. Writes {split}-{name}-helpers.jsonl.
"""
import argparse
import gc
import multiprocessing as mp
import time
from pathlib import Path

from evaluate import get_items, read_rows, write_rows
from translit.combine import Combiner, make_files
from translit.normalize import first_line


def answer(item):
    return item.id, COMBINE(item.direction, item.source, GUESSES[item.id])


def main(argv=None):
    global COMBINE, GUESSES
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--name", default="extended")
    p.add_argument("--split", choices=["val", "short", "test"], default="val")
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results/hinglishify-gemma-3-1b-extended")
    p.add_argument("--limit", type=int, default=0, help="items per group, for a quick check")
    p.add_argument("--workers", type=int, default=3)
    a = p.parse_args(argv)
    items, out, start = get_items(a), Path(a.out), time.time()
    raw, several = read_rows(out / f"{a.split}-{a.name}.jsonl", "raw"), out / "candidates" / f"{a.split}-{a.name}.jsonl"
    GUESSES = {i.id: [(first_line(raw[i.id]), 0.0)] for i in items}         # one answer, or the top few with their log probability
    if several.exists():
        GUESSES |= {i: top for i, top in read_rows(several, "top").items() if top}
    COMBINE = Combiner(make_files(a.data, "hi"))
    gc.collect()
    gc.freeze()                         # the workers share the big tables
    with mp.get_context("fork").Pool(a.workers) as pool:
        new = dict(pool.imap_unordered(answer, items, chunksize=10))
    write_rows(out / f"{a.split}-{a.name}-helpers.jsonl", [{"id": i.id, "raw": new[i.id]} for i in items])
    print(f"{a.name}: helpers answered {len(new)} questions in {(time.time() - start) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
