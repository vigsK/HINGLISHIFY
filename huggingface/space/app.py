"""The demo: type Roman or Hindi, get the other one. It answers with the same code that was scored."""
import json
import os

import spaces       # must come before torch, so the free shared GPU works
import gradio as gr
from huggingface_hub import hf_hub_download

from transliterate import Transliterator

MODEL = os.environ.get("MODEL", "vigsK/hinglishify-gemma-3-1b")     # a folder also works, for testing
MAX_CHARS = 300

counts_file = f"{MODEL}/word_counts.json" if os.path.isdir(MODEL) else hf_hub_download(MODEL, "word_counts.json")
with open(counts_file, encoding="utf-8") as f:
    transliterate = Transliterator(MODEL, counts=json.load(f))


@spaces.GPU(duration=30)
def answer(text):
    return transliterate(text)


def respond(text):
    """Check the input first, so an empty box does not use the GPU."""
    text = " ".join((text or "").split())
    if not text:
        raise gr.Error("Type something first.")
    if len(text) > MAX_CHARS:
        raise gr.Error(f"Please keep it under {MAX_CHARS} characters. This text has {len(text)}.")
    return answer(text)


demo = gr.Interface(
    fn=respond,
    inputs=gr.Textbox(label="Roman or Hindi text", lines=3, placeholder="kal milte hain"),
    outputs=gr.Textbox(label="Answer", lines=3),
    title="HINGLISHIFY",
    description="Write Hindi in Roman letters and get Hindi letters, or the other way round. "
                "The direction is found automatically. It changes the letters and does not translate.",
    article="**Known limits:** short chat spellings (`kl mil rhe h`), English words and rare words are often wrong. "
            "The last example shows this. Scores are in the "
            "[model card](https://huggingface.co/vigsK/hinglishify-gemma-3-1b), and the code is on "
            "[GitHub](https://github.com/vigsK/hinglishify).",
    examples=["kal mil rahe hain kya bro, 5 baje?", "मुझे कुछ समझ नहीं आ रहा", "ghumti", "kl mil rhe h kya bro, 5 bje?"],
    cache_examples=False,
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()
