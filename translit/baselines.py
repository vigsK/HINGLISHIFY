"""What the fine-tuned model is compared with: the original Gemma with instructions, and a dictionary."""
import random
import unicodedata

from .data import load_sentences, word_rows

SCRIPT = {"r2n": "Roman letters to Hindi (Devanagari script)", "n2r": "Hindi (Devanagari script) to Roman letters"}


def instruction_prompt(shots):
    """Instructions for the original model, which has never seen our short training prompt."""
    def make(tok, lang, direction, source):
        text = f"Transliterate from {SCRIPT[direction]}. Do not translate. Reply with only the transliteration."
        for r in shots.get(direction, []):
            text += f"\n\nInput: {r.source}\nOutput: {r.target}"
        text += f"\n\nInput: {source}\nOutput:"
        chat = tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True)
        return tok(chat, add_special_tokens=False)["input_ids"]
    return make


def pick_shots(root):
    """Three words and two short sentences per direction, from training data only."""
    rows, shots = word_rows(root, "hi") + load_sentences(root, "hi", 13)[0] * 4, {}        # the same order as for the saved scores
    random.Random(13).shuffle(rows)
    for d in ("r2n", "n2r"):
        words = [r for r in rows if r.direction == d and r.kind == "word"][:3]
        sentences = [r for r in rows if r.direction == d and r.kind == "sent" and len(r.source) < 80][:2]
        shots[d] = words + sentences
    return shots


def build_table(root, lang, direction):
    """The most common training answer for each word."""
    return {r.source: r.target for r in word_rows(root, lang) if r.direction == direction}


def lookup(text, table):
    """Word by word. Punctuation at the edges is kept; unknown words are copied unchanged."""
    out = []
    for word in text.split():
        inside = [i for i, c in enumerate(word) if unicodedata.category(c)[0] not in "PS"]
        a, b = (inside[0], inside[-1] + 1) if inside else (0, 0)
        out.append(word[:a] + table.get(word[a:b], word[a:b]) + word[b:])
    return " ".join(out)
