---
license: gemma
language:
- hi
base_model: google/gemma-3-1b-it
base_model_relation: finetune
library_name: transformers
pipeline_tag: text-generation
tags:
- transliteration
- hindi
- hinglish
---

# Hinglishify-Gemma-3-1B-Full

**Roman ↔ Hindi transliteration**

One small model that writes Hindi in Roman letters and Roman letters in Hindi. It changes the letters, not the language: it does not translate.

| Input | Output |
|---|---|
| `yr koi jugaad kr de, kl tk chahiye` | यार कोई जुगाड़ कर दे, कल तक चाहिए |
| मुझे कुछ समझ नहीं आ रहा | `mujhe kuch samajh nahi aa raha` |

This is the extended version of the HINGLISHIFY project (run G in its experiment log). The final model is [Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora), which is small enough to train on one free GPU. This one scores higher, but it was trained on an A100: `google/gemma-3-1b-it`, fully fine-tuned on 2.4 million rows made from the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina). It is a complete model, so you do not need the original Gemma. The **full system** is this model with two small helpers, a letter model and word counts, whose files are also here.

- **Try it:** [demo](https://huggingface.co/spaces/kv590/hinglishify)
- **Code, training and evaluation:** [GitHub](https://github.com/vigsK/hinglishify)

## Use it

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "vigsK/hinglishify-gemma-3-1b-full"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32, attn_implementation="eager")

def ask(text):      # "Roman to Hindi: ..." or "Hindi to Roman: ..."
    ids = tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
    out = model.generate(**ids, max_new_tokens=200, do_sample=False, top_k=None, top_p=None)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()

print(ask("Roman to Hindi: yr koi jugaad kr de, kl tk chahiye"))
print(ask("Hindi to Roman: नमस्ते दोस्त"))
```

- Type Roman text in lower case, because training did.
- Keep `eager` attention. The default attention gave wrong answers for some batches on a Kaggle T4.
- This short example is the model alone. For the full system, use `python transliterate.py "yr koi jugaad kr de" --model vigsK/hinglishify-gemma-3-1b-full` from the GitHub code. It downloads this page and uses the helpers' three files: `spellings.json`, `word_counts.json` and `word_groups.npz`.
- For chat with many short forms, the model alone was better (see below).

## Results

Dakshina's Hindi test set, all 16,942 questions. Capitals and punctuation are ignored, and any romanization that Dakshina lists for a word counts as correct.

| | Metric (%) | Original Gemma, 5 examples | Run C (before) | This model alone | **With helpers** |
|---|---|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 11.7 | 50.1 | 46.1 | **65.8** |
| | Character error rate ↓ | 47.9 | 18.2 | 15.8 | **9.8** |
| Hindi → Roman words | Exact match ↑ | 27.8 | 63.7 | 71.6 | **75.8** |
| | Character error rate ↓ | 29.8 | 10.3 | 7.2 | **5.5** |
| Roman → Hindi sentences | Word error rate ↓ | 94.4 | 19.3 | 9.5 | **8.9** |
| | Character error rate ↓ | 77.6 | 10.8 | 3.6 | **3.3** |
| Hindi → Roman sentences | Word error rate ↓ | 77.8 | 27.8 | **24.2** | **24.2** |
| | Character error rate ↓ | 56.4 | 8.3 | 6.5 | **6.2** |

- [Run C](https://huggingface.co/vigsK/hinglishify-gemma-3-1b) is an earlier run. Its scores include word counts for single Roman words.
- This system was chosen on validation, and this model was scored on the test set once. The test scores of earlier runs were known when it was designed, but no test data was used for training or for any setting.
- The helpers' word list comes from Wikipedia text and knows almost all of the test's Hindi words, though not their Roman spellings.

| Chat messages, word error rate ↓ | Run C | This model alone | With helpers |
|---|---|---|---|
| 30 messages as typed | 33.7 | **10.4** | 14.4 |
| The same messages, clean spelling | 9.4 | **5.4** | 6.9 |
| 50 slang and very short messages | 44.6 | **12.8** | 15.5 |

These sets are small, and we had read them while building the model.

## Limits

- **The helpers can hurt on chat and names.** They do not know slang: `mt kr yr` → मत कर या, where the model alone writes मत कर यार.
- **A common sentence can go wrong:** `kal milte hain` → काल मिलते हैं, not कल.
- **Most Roman spellings in training are simulated,** word by word, and the chat forms are made by rules.
- **Hindi → Roman has one reference per sentence,** so some good spellings count as errors.
- **English words, names and rare words** are often misspelled.
- **Hindi only.** Answers can contain mistakes, so check them before using them for anything important.

## Training

| | |
|---|---|
| Data | 2,399,748 rows, read once: 68% Hindi Wikipedia sentences with simulated Roman spellings, 23% single words, 9% of Dakshina's own sentence pairs |
| Simulated spellings | About 95% of the words get a spelling that people wrote in Dakshina. The others get one from a letter model and an earlier run |
| Method | Full fine-tuning of 698 million weights. Only the word-piece table is frozen |
| Settings | AdamW, learning rate 1e-4, 300 warm-up steps, then a straight line to zero, 16,384 tokens per step, 7,513 steps. The best step (6,606) was chosen on part of validation |
| Hardware | One A100, 3 h 24 min |

Validation and test sentences are never used. Words from the dev and test lists are blocked, except those that Dakshina's training sentences already contain.

## Licence

Gemma is provided under and subject to the Gemma Terms of Use found at [gemma.ai/resources/terms](https://gemma.ai/resources/terms). A copy is in `GEMMA_TERMS.html`, and the notice is in `NOTICE`. By using this model you agree to those terms, including the use restrictions in section 3.2 and the [Prohibited Use Policy](https://gemma.ai/resources/prohibited-use/).

**Modified files:** the model weights were changed from the original `google/gemma-3-1b-it` by the fine-tuning described above.

`word_counts.json`, `word_groups.npz` and `spellings.json` are made from Dakshina (Roark et al., 2020), whose Hindi text comes from Wikipedia and is licensed under CC BY-SA 4.0. The files have the same licence.
