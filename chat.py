"""Test a model on chat messages, in both directions.

python chat.py predict --out outputs/chat-lora      (the final model, Hinglishify-Gemma-3-1B-LoRA)
python chat.py predict --model vigsK/hinglishify-gemma-3-1b-extended --out results/hinglishify-gemma-3-1b-extended/chat      (Extended with its helpers)
python chat.py predict --adapter outputs/lora/best --out outputs/chat-lora         (your own LoRA training)
python chat.py report --out results/hinglishify-gemma-3-1b-extended/chat       (scores the saved answers, needs no GPU)

Roman to Hindi: each message is tried as typed ("kl mil rhe h") and with clean spelling ("kal mil rahe hain").
If only the clean one is right, the short spelling caused the mistake.
Hindi to Roman: spelling is free (में can be mein, men or me), so any usual spelling counts as right.
"""
import argparse
import csv
import difflib
import json
from collections import Counter
from pathlib import Path

from translit.data import Item
from translit.metrics import distance, score_one, summarise
from translit.normalize import clean_native, clean_roman, first_line, score_view

VERSIONS = {"typed": "As typed", "clean": "Clean spelling"}
hindi_view = lambda s: score_view(s, "native", "main")      # punctuation and emoji are ignored, as in the main scores
roman_view = lambda s: score_view(s, "roman", "main")


def other_spellings(row, view):
    """{main spelling: other accepted ones} from a cell such as "mein = men, me; hoon = hu"."""
    pairs = [p.split("=") for p in row["also_accept"].split(";") if p.strip()]
    return {view(a): [view(x) for x in b.split(",")] for a, b in pairs}


def load_messages(path, answer, view):
    """The messages. Every accepted spelling must belong to a word of the expected answer."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for main in other_spellings(row, view):
            if main not in view(row[answer]).split():
                raise ValueError(f"message {row['id']}: {main} is not in the expected answer")
    return rows


def table_row(*cells):
    return "| " + " | ".join(str(x).replace("|", "/") for x in cells) + " |"


# Roman to Hindi

def roman_items(rows):
    return [Item(f"{r['id']}-{v}", "hi", "r2n", "sent", clean_roman(r[v]), (r["hindi"],), r["hindi"]) for r in rows for v in VERSIONS]


def same_spelling(row, answer):
    """The answer without punctuation, with every accepted spelling changed to the main one."""
    change = {x: main for main, others in other_spellings(row, hindi_view).items() for x in others}
    return " ".join(change.get(w, w) for w in hindi_view(answer).split())


def score_hindi(row, answer):
    return score_one(Item(row["id"], "hi", "r2n", "sent", "", (row["hindi"],), row["hindi"]), same_spelling(row, answer))


def word_groups(row, answer):
    """{group: (right, total)} for words that were shortened when typed, and for words typed normally."""
    typed, clean, hindi = roman_view(row["typed"]).split(), roman_view(row["clean"]).split(), hindi_view(row["hindi"]).split()
    if not len(typed) == len(clean) == len(hindi):      # the words cannot be paired up safely
        return {"shortened": (0, 0), "unchanged": (0, 0)}
    blocks = difflib.SequenceMatcher(None, hindi, same_spelling(row, answer).split(), autojunk=False).get_matching_blocks()
    right = {n for b in blocks for n in range(b.a, b.a + b.size)}
    short = {n for n in range(len(hindi)) if typed[n] != clean[n]}
    usual = set(range(len(hindi))) - short
    return {"shortened": (len(short & right), len(short)), "unchanged": (len(usual & right), len(usual))}


def report_hindi(rows, answers):
    """answers: {"1-typed": answer, "1-clean": answer, ...}"""
    scores = {v: [score_hindi(r, answers[f"{r['id']}-{v}"]) for r in rows] for v in VERSIONS}
    names = {(1, 1): "both right", (0, 1): "only clean right", (1, 0): "only typed right", (0, 0): "both wrong"}
    results = [names[t["exact"], c["exact"]] for t, c in zip(scores["typed"], scores["clean"])]

    lines = [f"# Chat messages, Roman to Hindi ({len(rows)})\n", "| Version | Fully right | WER | CER |", "|---|---|---|---|"]
    for v, name in VERSIONS.items():
        total = summarise(scores[v])
        lines.append(table_row(name, f"{sum(s['exact'] for s in scores[v])} of {len(rows)}", f"{total['wer']:.1f}", f"{total['cer']:.1f}"))

    lines += ["\n## Words right\n", "| Words | In the typed version | Same words, clean spelling |", "|---|---|---|"]
    for group, name in (("shortened", "Shortened when typed"), ("unchanged", "Typed normally")):
        counts = [[word_groups(r, answers[f"{r['id']}-{v}"])[group] for r in rows] for v in VERSIONS]
        lines.append(table_row(name, *(f"{sum(x for x, _ in c)} of {sum(n for _, n in c)}" for c in counts)))

    lines += ["\n## By type of message\n", "| Type | Messages | WER as typed | WER clean |", "|---|---|---|---|"]
    for kind in dict.fromkeys(r["type"] for r in rows):
        where = [n for n, r in enumerate(rows) if r["type"] == kind]
        lines.append(table_row(kind, len(where), *(f"{summarise([scores[v][n] for n in where])['wer']:.1f}" for v in VERSIONS)))

    lines += ["\n## What went wrong\n", "| Result | Messages |", "|---|---|", *(table_row(*x) for x in Counter(results).most_common())]
    lines += ["\n## Every message\n", "| # | As typed | Correct Hindi | Answer to typed | Answer to clean | Result |", "|---|---|---|---|---|---|"]
    lines += [table_row(r["id"], r["typed"], r["hindi"], answers[f"{r['id']}-typed"], answers[f"{r['id']}-clean"], x) for r, x in zip(rows, results)]
    return "\n".join(lines) + "\n"


# Hindi to Roman

def hindi_items(rows):
    return [Item(r["id"], "hi", "n2r", "sent", clean_native(r["hindi"]), (r["roman"],), r["hindi"]) for r in rows]


def loose(word):
    """Ignore small differences that people ignore: theek = thik, hoon = hun, wo = vo, phone = fone, kuchh = kuch."""
    for a, b in (("aa", "a"), ("ee", "i"), ("oo", "u"), ("w", "v"), ("ph", "f"), ("chh", "ch")):
        word = word.replace(a, b)
    return word


def word_errors(row, answer):
    """Fewest wrong, missing or extra words. The same counting as WER, but each word may have several right spellings."""
    others = other_spellings(row, roman_view)
    right = [{loose(x) for x in [w, *others.get(w, [])]} for w in roman_view(row["roman"]).split()]
    got = [loose(w) for w in roman_view(answer).split()]
    line = list(range(len(got) + 1))
    for i, accepted in enumerate(right, 1):
        new = [i]
        for j, word in enumerate(got, 1):
            new.append(min(line[j] + 1, new[j - 1] + 1, line[j - 1] + (word not in accepted)))
        line = new
    return line[-1]


def report_roman(rows, answers):
    """answers: {message id: answer}"""
    words = [len(roman_view(r["roman"]).split()) for r in rows]
    usual = [word_errors(r, answers[r["id"]]) for r in rows]
    first = [distance(roman_view(answers[r["id"]]).split(), roman_view(r["roman"]).split()) for r in rows]

    lines = [f"# Chat messages, Hindi to Roman ({len(rows)})\n", "| What counts as right | Messages fully right | WER |", "|---|---|---|"]
    for name, errors in (("Any usual spelling", usual), ("Only the first listed spelling", first)):
        lines.append(table_row(name, f"{errors.count(0)} of {len(rows)}", f"{100 * sum(errors) / sum(words):.1f}"))

    lines += ["\n## By type of message (any usual spelling)\n", "| Type | Fully right | WER |", "|---|---|---|"]
    for kind in dict.fromkeys(r["type"] for r in rows):
        where = [n for n, r in enumerate(rows) if r["type"] == kind]
        wer = 100 * sum(usual[n] for n in where) / sum(words[n] for n in where)
        lines.append(table_row(kind, f"{sum(usual[n] == 0 for n in where)} of {len(where)}", f"{wer:.1f}"))

    lines += ["\n## Every message\n", "| # | Hindi | Expected | Answer | Wrong words |", "|---|---|---|---|---|"]
    lines += [table_row(r["id"], r["hindi"], r["roman"], answers[r["id"]], wrong) for r, wrong in zip(rows, usual)]
    return "\n".join(lines) + "\n"


# name: (expected answer's column, its view, items to ask, report)
TESTS = {"roman_to_hindi": ("hindi", hindi_view, roman_items, report_hindi),
         "hindi_to_roman": ("roman", roman_view, hindi_items, report_roman)}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["predict", "report"])
    p.add_argument("--messages", default="chat_messages")
    p.add_argument("--model", help="default: the published final model, or the original Gemma if there is an adapter")
    p.add_argument("--adapter", help="LoRA weights, such as Hinglishify-Gemma-3-1B-LoRA's. Scored without helpers")
    p.add_argument("--out", default="results/hinglishify-gemma-3-1b-lora/chat")
    p.add_argument("--limit", type=int, help="only the first few messages, for a quick check")
    a = p.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.command == "predict":
        if a.adapter:
            from translit.generate import generate, load_model
            model, tok = load_model(a.model or "google/gemma-3-1b-it", a.adapter)
            ask = lambda items: generate(model, tok, items, batch_size=1)       # one at a time: few messages, and no padding
        else:
            from transliterate import FINAL, load_final
            final = load_final(a.model or FINAL)
            ask = lambda items: [final(i.source) for i in items]
    for name, (answer, view, make_items, report) in TESTS.items():
        if not Path(a.messages, f"{name}.csv").exists():      # a set of messages may cover one direction only
            continue
        rows = load_messages(Path(a.messages, f"{name}.csv"), answer, view)[:a.limit]
        saved = out / f"{name}.jsonl"
        if a.command == "predict":
            items = make_items(rows)
            lines = [json.dumps({"id": i.id, "raw": x}, ensure_ascii=False) for i, x in zip(items, ask(items))]
            saved.write_text("\n".join(lines) + "\n", encoding="utf-8")
        answers = {r["id"]: first_line(r["raw"]) for r in map(json.loads, saved.read_text(encoding="utf-8").splitlines())}
        text = report(rows, answers)
        (out / f"{name}.md").write_text(text, encoding="utf-8")
        print(text)


if __name__ == "__main__":
    main()
