"""Use the final model, Hinglishify-Gemma-3-1B-LoRA, on any text. Hindi letters go to Roman, everything else goes to Hindi.

python transliterate.py "yr koi jugaad kr de" "नमस्ते दोस्त"                          (downloads the final model)
python transliterate.py "yr koi jugaad kr de" --model vigsK/hinglishify-gemma-3-1b-extended                 (the Extended model and its helpers)
python transliterate.py "yr koi jugaad kr de" --model google/gemma-3-1b-it --adapter outputs/lora/best --counts data/hi/word_counts.json     (your own LoRA training)
"""
import argparse
import os

from translit.data import Item
from translit.generate import generate, load_model
from translit.normalize import clean_native, clean_roman, first_line
from translit.rerank import BEAMS, FINAL_WEIGHT, load_counts, pick

FINAL = "vigsK/hinglishify-gemma-3-1b-lora"
EXTENDED = "vigsK/hinglishify-gemma-3-1b-extended"


def direction_of(text):
    return "n2r" if any("\u0900" <= c <= "\u097f" for c in text) else "r2n"


class Transliterator:
    """A model and what helps it: the three helpers (Extended), or only word counts for single Roman words (LoRA)."""

    def __init__(self, model, adapter=None, counts=None, helpers=None):
        self.model, self.tok = load_model(model, adapter)
        self.counts, self.helpers = counts or {}, helpers

    def guess(self, text):
        """The model's part, the only one that needs a GPU: [(answer, log probability)]. 4 for a single Roman word, else 1."""
        direction = direction_of(text)
        text = (clean_native if direction == "n2r" else clean_roman)(text)
        item = Item("", "hi", direction, "", text, (), "")
        if direction == "r2n" and len(text.split()) == 1:       # a single word has no context, so word counts help
            return [(first_line(x), p) for x, p in generate(self.model, self.tok, [item], beams=BEAMS)[0]]
        return [(first_line(generate(self.model, self.tok, [item])[0]), 0.0)]

    def choose(self, text, guesses):
        """The final answer."""
        if self.helpers:
            return self.helpers(direction_of(text), text, guesses)
        return pick(guesses, self.counts, FINAL_WEIGHT)

    def __call__(self, text):
        return self.choose(text, self.guess(text))


def load_final(name=FINAL):
    """A published model and what helps it, from a folder or from Hugging Face. Only Extended's files include the helpers."""
    if not os.path.isdir(name):
        from huggingface_hub import snapshot_download
        name = snapshot_download(name)
    if os.path.exists(os.path.join(name, "spellings.json")):
        from translit.combine import Combiner
        return Transliterator(name, helpers=Combiner(name))
    return Transliterator(name, counts=load_counts("data", "hi", os.path.join(name, "word_counts.json")))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", nargs="+")
    p.add_argument("--model", default=FINAL)
    p.add_argument("--adapter", help="LoRA weights, such as Hinglishify-Gemma-3-1B-LoRA's")
    p.add_argument("--counts", help="for LoRA weights: the word counts file, made from Wikipedia text if it is missing")
    a = p.parse_args(argv)
    if a.adapter:
        transliterate = Transliterator(a.model, a.adapter, load_counts("data", "hi", a.counts))
    else:
        transliterate = load_final(a.model)
    for text in a.text:
        print(f"{text} → {transliterate(text)}")


if __name__ == "__main__":
    main()
