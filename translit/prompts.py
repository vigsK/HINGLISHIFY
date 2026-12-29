"""Turn rows into prompts and token ids. Training and inference share prompt_ids()."""
NAMES = {"hi": "Hindi", "te": "Telugu"}
IGNORE = -100                      # PyTorch's loss skips this label
END = "<end_of_turn>"


def user_text(lang, direction, source):
    a, b = ("Roman", NAMES[lang]) if direction == "r2n" else (NAMES[lang], "Roman")
    return f"{a} to {b}: {source}"


def prompt_ids(tok, lang, direction, source):
    text = tok.apply_chat_template([{"role": "user", "content": user_text(lang, direction, source)}],
                                   tokenize=False, add_generation_prompt=True)
    # The template already contains <bos>, so do not let the tokenizer add another.
    return tok(text, add_special_tokens=False)["input_ids"]


def encode(tok, row):
    prompt = prompt_ids(tok, row.lang, row.direction, row.source)
    answer = tok(row.target + END, add_special_tokens=False)["input_ids"]
    return {"input_ids": prompt + answer, "labels": [IGNORE] * len(prompt) + answer}
