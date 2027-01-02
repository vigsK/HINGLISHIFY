---
title: HINGLISHIFY
emoji: 🔤
colorFrom: indigo
colorTo: green
sdk: gradio
sdk_version: 6.34.0
python_version: 3.12.12
app_file: app.py
models:
- vigsK/hinglishify-gemma-3-1b-lora
- vigsK/hinglishify-gemma-3-1b-extended
short_description: Roman ↔ Hindi transliteration with Gemma 3 1B
---

Type Hindi in Roman letters or in Hindi letters, and get the other one. The direction is found automatically. The arrows between the two sides turn the answer back into the other script.

Two models, both made from Gemma 3 1B:
- **Hinglishify-Gemma-3-1B-LoRA (the final model):** LoRA on about 123,000 rows per pass, on a Colab L4.
- **Hinglishify-Gemma-3-1B-Extended:** full fine-tuning on 2.4 million rows, on an A100. It scores higher.

The **Helpers** switch turns a small letter model and word counts on or off, for either model. It starts switched on. LoRA's test scores are without the helpers. Word counts for single Roman words are always on.

The demo uses the same answering code as the scores in the [model card](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora). Code and evaluation: [GitHub](https://github.com/vigsK/hinglishify).
