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
- lora
---

# Hinglishify-Gemma-3-1B-LoRA

**Roman ↔ Hindi transliteration**, trained with more everyday sentences and shortened spellings such as `kl mil rhe h`. It changes the letters, not the language: it does not translate.

This is the **final model** of the HINGLISHIFY project (run F in its experiment log). LoRA is small enough to train on one free GPU, which is why it was chosen. The extended version, [Hinglishify-Gemma-3-1B-Extended](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-extended), trains all layers on much more data on an A100 and scores higher.

This page was called `hinglishify-gemma-3-1b-chat-v2` before.

- **Try it:** [demo](https://huggingface.co/spaces/kv590/hinglishify)
- **Code and evaluation:** [GitHub](https://github.com/vigsK/hinglishify)

## Use it

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "vigsK/hinglishify-gemma-3-1b-lora"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32, attn_implementation="eager")

def ask(text):      # "Roman to Hindi: ..." or "Hindi to Roman: ..."
    ids = tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
    out = model.generate(**ids, max_new_tokens=200, do_sample=False, top_k=None, top_p=None)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()

print(ask("Roman to Hindi: kl mil rhe h"))
print(ask("Hindi to Roman: नमस्ते दोस्त"))
```

- Type Roman text in lower case, because training did.
- Keep `eager` attention. The default attention gave wrong answers for some batches on a Kaggle T4.
- This short example is the model alone. The scores below also use two fixes: the model may not write the same vowel sign or dot twice in a row, and `word_counts.json` helps to choose between 4 answers for a single Roman word.
- `lora/` has only the trained changes (104 MB), for use with the original Gemma.

## Training

LoRA (rank 32) on the original Gemma, 3 passes. The best step (4,347) was chosen on validation. All data comes from the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina):

- run C's training data
- a shortened copy of the Roman → Hindi sentences, made by rules: `nahi` → `nhi`
- up to 5,000 everyday Wikipedia sentences per pass. Each Roman word is a spelling that people wrote in Dakshina

## Results

Capitals and punctuation are ignored.

| | Run C (earlier) | Run E (earlier) | **This model (final)** | Extended model |
|---|---|---|---|---|
| 30 chat messages as typed, word error rate ↓ | 33.7 | 21.8 | 16.8 | 10.4 |
| The same messages, clean spelling, word error rate ↓ | 9.4 | 9.9 | 10.4 | 5.4 |
| 50 slang and very short messages, word error rate ↓ | 44.6 | 24.8 | 19.8 | 12.8 |
| 508 shortened validation sentences, word error rate ↓ | 28.1 | 20.6 | 17.8 | 9.8 |
| Test: Roman → Hindi sentences, word error rate ↓ | 19.3 | 18.5 | 15.8 | 9.5 |
| Test: Hindi → Roman sentences, word error rate ↓ | 27.8 | 28.2 | 29.0 | 24.2 |
| Test: Roman → Hindi words, exact match ↑ | 50.1 | 48.2 | 47.7 | 53.4 |
| Test: Hindi → Roman words, exact match ↑ | 63.7 | 65.9 | 63.2 | 71.6 |

- All four use word counts for single Roman words, and none uses the helpers.
- This model was made the final one after the test scores of all four were known, because of the GPU it needs, not because of the scores. No test data was used for training or for any setting.
- Rules like the ones used in training made the shortened validation sentences, so those scores are a little flattering.

## Limits

- **Single Roman words and Hindi → Roman sentences** are a little worse than in run C, an earlier run.
- **It can get stuck** and repeat itself in a long sentence: 7 of 10,000 test sentences.
- **The chat sets are small,** were not collected from real chats, and had been read before this model was built.
- **Shortened spellings in training are made by rules,** not collected from real chats.
- **English, names and rare words** are often wrong.
- **Hindi only.** Answers can contain mistakes, so check them before using them for anything important.

## Licence

Gemma is provided under and subject to the Gemma Terms of Use found at [gemma.ai/resources/terms](https://gemma.ai/resources/terms). A copy is in `GEMMA_TERMS.html`, and the notice is in `NOTICE`. By using this model you agree to those terms, including the use restrictions in section 3.2 and the [Prohibited Use Policy](https://gemma.ai/resources/prohibited-use/).

**Modified files:** the model weights were changed from the original `google/gemma-3-1b-it` by the fine-tuning described above.

`word_counts.json` is made from Dakshina's Hindi Wikipedia text (Roark et al., 2020), which is licensed under CC BY-SA 4.0. The file has the same licence.
