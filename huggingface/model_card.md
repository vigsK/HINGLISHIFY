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

# HINGLISHIFY: Roman ↔ Hindi transliteration

One small model that writes Hindi in Roman letters and Roman letters in Hindi. It changes the letters, not the language: it does not translate.

| Input | Output |
|---|---|
| `kal mil rahe hain kya bro, 5 baje?` | कल मिल रहे हैं क्या ब्रो, 5 बजे? |
| मुझे कुछ समझ नहीं आ रहा | `mujhe kuch samajh nahi aa raha` |

This is `google/gemma-3-1b-it`, fine-tuned with LoRA on the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina). The LoRA weights are already merged in, so you only need this repository.

- **Try it:** [demo](https://huggingface.co/spaces/vigsK/hinglishify)
- **Code, training and evaluation:** [GitHub](https://github.com/vigsK/hinglishify)

## Use it

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "vigsK/hinglishify-gemma-3-1b"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32, attn_implementation="eager")

def ask(text):      # "Roman to Hindi: ..." or "Hindi to Roman: ..."
    ids = tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
    out = model.generate(**ids, max_new_tokens=200, do_sample=False, top_k=None, top_p=None)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()

print(ask("Roman to Hindi: kal milte hain"))
print(ask("Hindi to Roman: नमस्ते दोस्त"))
```

- Type Roman text in lower case, because training did.
- Keep `eager` attention. The default attention gave wrong answers for some batches on a Kaggle T4.
- This short example is the model alone. The scores below also use two fixes from the GitHub code: the model may not write the same vowel sign or dot twice in a row, and `word_counts.json` helps to choose between 4 answers for a single Roman word. `python transliterate.py` and the demo use both.

## Results

Dakshina's Hindi test set, scored once, after every choice was made on validation. Capitals and punctuation are ignored, and any romanization that Dakshina lists for a word counts as correct.

| | Metric (%) | Original Gemma, 5 examples | This model |
|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 11.7 | **50.1** |
| | Character error rate ↓ | 47.9 | **18.2** |
| Hindi → Roman words | Exact match ↑ | 27.8 | **63.7** |
| | Character error rate ↓ | 29.8 | **10.3** |
| Roman → Hindi sentences | Word error rate ↓ | 94.4 | **19.3** |
| | Character error rate ↓ | 77.6 | **10.8** |
| Hindi → Roman sentences | Word error rate ↓ | 77.8 | **27.8** |
| | Character error rate ↓ | 56.4 | **8.3** |

Without word counts, Roman → Hindi words score 39.2 exact match and 22.0 character error rate.

## Limits

- **Short chat spellings break it.** On 30 chat-style messages, word error rate is 33.7 as typed (`kl mil rhe h`) and 9.4 with clean spelling (`kal mil rahe hain`).
- **New words are weak.** Inside test sentences, 23.1% of the Hindi words that training never contained come out right from Roman.
- **English words** in Roman text are often misspelled in Hindi letters: `assignment` → असेम्बलमेंट.
- **Hindi only.** Answers can contain mistakes, so check them before using them for anything important.

## Training

| | |
|---|---|
| Data | Dakshina word lists (train split), sentences (dev split, with 500 held out), and 6,262 generated Roman → Hindi pairs |
| Generated pairs | Real Hindi Wikipedia sentences. An earlier run of this model wrote the Roman side, and a sound check kept the good ones |
| Method | LoRA, rank 32, alpha 64, dropout 0.1 |
| Length | 2 passes, 3,238 steps, batch 64, learning rate 2e-4. The best step (2,835) was chosen on validation |
| Hardware | One Kaggle T4, about 2 h 35 min |

No test data was used for training or for any choice.

## Licence

Gemma is provided under and subject to the Gemma Terms of Use found at [gemma.ai/resources/terms](https://gemma.ai/resources/terms). A copy is in `GEMMA_TERMS.html`, and the notice is in `NOTICE`. By using this model you agree to those terms, including the use restrictions in section 3.2 and the [Prohibited Use Policy](https://gemma.ai/resources/prohibited-use/).

**Modified files:** the model weights were changed from the original `google/gemma-3-1b-it` by the fine-tuning described above.

`word_counts.json` is made from Dakshina's Hindi Wikipedia text (Roark et al., 2020), which is licensed under CC BY-SA 4.0. The file has the same licence.
