"""Use the final model on any text. Hindi letters go to Roman, everything else goes to Hindi.

python transliterate.py "kal milte hain" "नमस्ते दोस्त"
"""
import argparse

from translit.data import Item
from translit.generate import generate, load_model
from translit.normalize import clean_native, clean_roman, first_line
from translit.rerank import BEAMS, FINAL_WEIGHT, load_counts, pick


def direction_of(text):
    return "n2r" if any("\u0900" <= c <= "\u097f" for c in text) else "r2n"


class Transliterator:
    def __init__(self, model, adapter=None, counts=None):
        self.model, self.tok = load_model(model, adapter)
        self.counts = counts or {}

    def __call__(self, text):
        direction = direction_of(text)
        text = (clean_native if direction == "n2r" else clean_roman)(text)
        item = Item("", "hi", direction, "", text, (), "")
        if direction == "r2n" and len(text.split()) == 1:       # a single word has no context, so word counts help
            answers = generate(self.model, self.tok, [item], beams=BEAMS)[0]
            return pick([(first_line(x), p) for x, p in answers], self.counts, FINAL_WEIGHT)
        return first_line(generate(self.model, self.tok, [item])[0])


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("text", nargs="+")
    p.add_argument("--model", default="google/gemma-3-1b-it")
    p.add_argument("--adapter", default="outputs/C/best")
    p.add_argument("--counts", help="word counts file (default: made from the Wikipedia training text)")
    a = p.parse_args(argv)
    transliterate = Transliterator(a.model, a.adapter, load_counts("data", "hi", a.counts))
    for text in a.text:
        print(f"{text} → {transliterate(text)}")


if __name__ == "__main__":
    main()
