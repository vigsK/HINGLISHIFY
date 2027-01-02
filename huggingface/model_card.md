---
license: gemma
language:
- hi
base_model: google/gemma-3-1b-it
base_model_relation: finetune
library_name: transformers
pipeline_tag: text-generation
metrics:
- cer
- wer
- exact_match
tags:
- transliteration
- hindi
- hinglish
---

# Hinglishify-Gemma-3-1B-Extended

**Roman ↔ Hindi transliteration with a fully fine-tuned Gemma 3 1B**

Hinglishify-Gemma-3-1B-Extended converts Hindi between Roman letters and Devanagari, in both directions and with one model. It changes the script, not the language: it does not translate.

| Input | Output |
|---|---|
| `yr koi jugaad kr de, kl tk chahiye` | यार कोई जुगाड़ कर दे, कल तक चाहिए |
| मुझे कुछ समझ नहीं आ रहा | `mujhe kuch samajh nahi aa raha` |

[Demo](https://huggingface.co/spaces/kv590/hinglishify) · [Code](https://github.com/vigsK/HINGLISHIFY) · [LoRA model](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora)

## Model details

| | |
|---|---|
| **Base model** | `google/gemma-3-1b-it` |
| **Method** | Full fine-tuning: 698 million of 1.0 billion weights, with the token embedding frozen |
| **Training data** | 2,399,748 rows made from the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina) |
| **Format** | Complete model in bf16, 2.0 GB. The original Gemma is not needed |
| **Optional helpers** | A letter model and word counts, which correct the model's words |
| **Licence** | [Gemma Terms of Use](https://gemma.ai/resources/terms) |

This is the extended version of the HINGLISHIFY project. The project's final model is [Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora), which is small enough to train on one free GPU. This model scores higher, but it was trained on an A100.

## Quick start

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "vigsK/hinglishify-gemma-3-1b-extended"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32, attn_implementation="eager")

def ask(text):      # "Roman to Hindi: ..." or "Hindi to Roman: ..."
    ids = tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
    out = model.generate(**ids, max_new_tokens=200, do_sample=False, top_k=None, top_p=None)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()

print(ask("Roman to Hindi: yr koi jugaad kr de, kl tk chahiye"))
print(ask("Hindi to Roman: नमस्ते दोस्त"))
```

- **Input:** write Roman text in lower case, as in training.
- **Attention:** keep `eager`. The default attention gave wrong answers for some batches on a T4 GPU.
- **Helpers:** the example above runs the model alone. To add the helpers, use the [project code](https://github.com/vigsK/HINGLISHIFY):

```bash
python transliterate.py "yr koi jugaad kr de" --model vigsK/hinglishify-gemma-3-1b-extended
```

**Which setup to use:** the model alone for chat messages with short forms, and the model with helpers for single words and standard text.

## Architecture and training

![Diagram of the full fine-tuning run: training data, the Gemma 3 1B layers that are trained or frozen, the training step, and use](extended-architecture.png)

**Data.** People's Roman spellings of whole sentences are scarce, so most rows are simulated: each word of a real Wikipedia sentence gets a likely Roman spelling. About 95% of these words have spellings that people wrote in Dakshina. The others use a letter model and the LoRA model.

| Rows | Share |
|---|---|
| Simulated sentences; 30% of the Roman → Hindi ones use chat spelling (`dekh` → `dkh`) | 68% |
| Single words, both directions | 23% |
| Dakshina's own sentence pairs, mostly in the last fifth of training | 9% |

**Settings**

| | |
|---|---|
| **Optimizer** | AdamW, weight decay 0.01, gradients clipped at 1.0 |
| **Learning rate** | 1e-4 peak, 300 warm-up steps, then linear decay to zero |
| **Batch** | 16,384 tokens, in pieces of up to 4,096 |
| **Precision** | bf16 mixed precision |
| **Length** | 7,513 steps, one pass over the data |
| **Published checkpoint** | Step 6,606, the lowest mean character error rate on part of validation |
| **Hardware** | One A100 (40 GB), 3 h 24 min |

## Evaluation

All scores are percentages on Dakshina's Hindi test set (16,942 questions). Capitals and punctuation are ignored, and any romanization that Dakshina lists for a word counts as correct.

| Task | Metric | Gemma 3 1B, 5 examples | LoRA model | This model | **This model + helpers** |
|---|---|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 11.7 | 47.7 | 46.1 | **65.8** |
| | CER ↓ | 47.9 | 19.3 | 15.8 | **9.8** |
| Hindi → Roman words | Exact match ↑ | 27.8 | 63.2 | 71.6 | **75.8** |
| | CER ↓ | 29.8 | 10.1 | 7.2 | **5.5** |
| Roman → Hindi sentences | WER ↓ | 94.4 | 15.8 | 9.5 | **8.9** |
| | CER ↓ | 77.6 | 7.9 | 3.6 | **3.3** |
| Hindi → Roman sentences | WER ↓ | 77.8 | 29.0 | **24.2** | **24.2** |
| | CER ↓ | 56.4 | 8.8 | 6.5 | **6.2** |

CER is the character error rate and WER the word error rate. The LoRA column uses word counts for single Roman words; with the same word counts, this model reaches 53.4 on Roman → Hindi words.

**Chat messages (Roman → Hindi, WER ↓)**

| Test set | LoRA model | **This model** | This model + helpers |
|---|---|---|---|
| 30 messages as typed | 16.8 | **10.4** | 14.4 |
| The same messages, clean spelling | 10.4 | **5.4** | 6.9 |
| 50 slang and very short messages | 19.8 | **12.8** | 15.5 |

**How to read these scores**

- **Test data** was not used for training or for any setting. This model was chosen on validation and scored on the test set once, but the test scores of earlier runs were known when it was designed.
- **Chat sets** are small, and we had read them while building the model.
- **Helpers** use a word list from Wikipedia text. It contains almost all of the test's Hindi words, but not their Roman spellings.
- **Hindi → Roman sentences** have one reference each, so some good spellings count as errors.

95% intervals are in the [full test report](https://github.com/vigsK/HINGLISHIFY/blob/main/results/hinglishify-gemma-3-1b-extended/test-report.md).

## Intended use and limitations

**Intended for** transliterating Hindi text, such as messages and search queries, and for research on romanized Hindi.

**Not intended for** translation, other languages, or general chat. Check the output before using it for anything important.

**Known limitations**

- **English words, names and rare words** are often misspelled.
- **Common words can go wrong in context:** `kal milte hain` → काल मिलते हैं, not कल.
- **The helpers do not know slang:** `mt kr yr` → मत कर या, where the model alone correctly writes मत कर यार.
- **Training text is mostly simulated.** Roman spellings are drawn word by word, and chat forms are made by rules, so real chat can differ.

## Licence

Gemma is provided under and subject to the Gemma Terms of Use found at [gemma.ai/resources/terms](https://gemma.ai/resources/terms). A copy is in `GEMMA_TERMS.html`, and the notice is in `NOTICE`. By using this model you agree to those terms, including the use restrictions in section 3.2 and the [Prohibited Use Policy](https://gemma.ai/resources/prohibited-use/).

**Modified files:** the model weights were changed from the original `google/gemma-3-1b-it` by the fine-tuning described above.

`word_counts.json`, `word_groups.npz` and `spellings.json` are made from Dakshina, whose Hindi text comes from Wikipedia and is licensed under CC BY-SA 4.0. These files have the same licence.

## References

- Roark et al. (2020), [Processing South Asian Languages Written in the Latin Script: the Dakshina Dataset](https://aclanthology.org/2020.lrec-1.294/)
- Kirov et al. (2024), [Context-aware Transliteration of Romanized South Asian Languages](https://aclanthology.org/2024.cl-2.2/)
- Gemma Team (2025), [Gemma 3 Technical Report](https://arxiv.org/abs/2503.19786)
