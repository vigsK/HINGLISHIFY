# HINGLISHIFY (SARVAM AI ASSIGNMENT)

**Roman ↔ Hindi transliteration with Gemma 3 1B.** 

```
yr koi jugaad kr de, kl tk chahiye   →   यार कोई जुगाड़ कर दे, कल तक चाहिए
कल 5 बजे मिलते हैं                       →   kal 5 baje milte hain
```

- **Final model:** [Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora) (LoRA finetuning on Colab L4 and T4)
- **Extended version:** [Hinglishify-Gemma-3-1B-Full](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-full) (full finetuning on an A100; scores higher)
- **Demo:** [Hugging Face Space](https://huggingface.co/spaces/kv590/hinglishify) 
- **Data:** [Dakshina](https://github.com/google-research-datasets/dakshina) (hindi only)

## Architecture Overview

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 70, "rankSpacing": 60, "padding": 18, "wrappingWidth": 320}, "themeVariables": {"fontSize": "18px"}}}%%
flowchart TB
    D["<b>Dakshina Hindi</b><br/>words, sentences, Wikipedia text"]:::data
    R["<b>About 123,000 training rows per epoch</b><br/>with everyday sentences and chat spelling"]:::step
    G["<b>Fine-tune Gemma 3 1B with LoRA</b><br/>rank 32, both directions"]:::step
    H["<b>Word counts</b><br/>choose between answers for single Roman words"]:::step
    V["<b>Validation</b><br/>held out"]:::held
    F["<b>Final system</b><br/>LoRA + word counts"]:::out
    T["<b>Test split</b><br/>16,942 questions"]:::held
    E["<b>Final scores</b>"]:::out

    D --> R --> G --> F --> E
    D --> H --> F
    V -->|"chooses the best step"| G
    T --> E

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#0f172a
    classDef step fill:#f8fafc,stroke:#94a3b8,stroke-width:2px,color:#0f172a
    classDef held fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#0f172a
    classDef out fill:#f8fafc,stroke:#94a3b8,stroke-width:2px,color:#0f172a
```

## Results

![Comparison Benchmark](results/test-scores.png)

- **Why LoRA is the final model:** it is small enough to train on one free GPU, as the assignment suggests. Full scores higher, but it was trained on an A100.

**Compared with industry models**

![Published scores of other models on Roman to Hindi words](results/industry-comparison.png)

- **Sources:** published Dakshina scores, not run by us: [IndicXlit](https://aclanthology.org/2023.findings-emnlp.4/), [GPT, Gemma 3 27B and Mistral](https://arxiv.org/abs/2505.19851). We found none for Hindi → Roman.


<details>
<summary><b>All metrics</b></summary>

| | Metric | Original Gemma, no examples | Original Gemma, 5 examples | LoRA alone | **LoRA + word counts (final)** | Full alone | Full + helpers |
|---|---|---|---|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 6.9 | 11.7 | 36.3 | **47.7** | 46.1 | 65.8 |
| | CER ↓ | 62.2 | 47.9 | 22.6 | **19.3** | 15.8 | 9.8 |
| Hindi → Roman words | Exact match ↑ | 5.6 | 27.8 | 63.2 | **63.2** | 71.6 | 75.8 |
| | CER ↓ | 81.9 | 29.8 | 10.1 | **10.1** | 7.2 | 5.5 |
| Roman → Hindi sentences | WER ↓ | 89.7 | 94.4 | 15.8 | **15.8** | 9.5 | 8.9 |
| | CER ↓ | 73.3 | 77.6 | 7.9 | **7.9** | 3.6 | 3.3 |
| Hindi → Roman sentences | WER ↓ | 96.2 | 77.8 | 29.0 | **29.0** | 24.2 | 24.2 |
| | CER ↓ | 76.3 | 56.4 | 8.8 | **8.8** | 6.5 | 6.2 |

Dakshina's Hindi test set, 16,942 questions, in percent. ↑ higher is better, ↓ lower is better.

</details>

- **Scoring:** any romanization that Dakshina lists is correct; capitals and punctuation are ignored.
- **Test set:** never used for training or settings. LoRA was made the final model after both models' test scores were known, because of the GPU, not the scores.
- **Word counts:** they change only the single Roman words. Full alone has none; with them it gets 53.4, not 46.1.
- **Helpers:** a letter model and word counts, used with Full. On validation they help LoRA too, but that was never scored on the test set.
- **Reports:** [LoRA (final)](results/hinglishify-gemma-3-1b-lora/test-report.md), [Full](results/hinglishify-gemma-3-1b-full/test-report.md), [original Gemma](results/original-gemma/test-report.md).

**Optimised (quantised) versions of Full**

| | 32-bit (used for the test scores) | 16-bit | 8-bit | 4-bit |
|---|---|---|---|---|
| Size of the weights ↓ | 4.00 GB | 2.00 GB | 1.30 GB | **0.95 GB** |
| Peak GPU memory ↓ | 5.04 GB | 2.52 GB | 1.98 GB | **1.51 GB** |
| Time for one chat message ↓ | **543 ms** | 633 ms | 1,968 ms | 748 ms |
| Sentences per second, in batches ↑ | **12.5** | 12.3 | 4.0 | 9.5 |
| Roman → Hindi words, exact match ↑ | 66.7 | 66.7 | 66.6 | 66.5 |
| Hindi → Roman words, exact match ↑ | 74.4 | 74.4 | 74.5 | 74.2 |
| Roman → Hindi sentences, WER ↓ | 8.7 | 8.7 | 8.7 | 8.7 |
| Hindi → Roman sentences, WER ↓ | 23.8 | 23.8 | 23.8 | 23.9 |


## Data and training

LoRA's training rows, about 123,000 per epoch:

| Rows | Source |
|---|---|
| 77,018 single words | Dakshina's word lists and training sentences, both directions |
| 17,756 sentences | Dakshina's dev sentences without the held-out ones, two versions each |
| 5,761 words and 3,131 sentences | Generated pairs: real Wikipedia sentences with new words, Roman side written by an earlier LoRA run |
| Up to 5,000 sentences | Everyday Wikipedia sentences with Roman spellings that people wrote |
| The rest | Shortened copies of the Roman → Hindi sentences (`nahi` → `nhi`) |

Full's 2,399,748 training rows:

| Rows | Share | Source |
|---|---|---|
| Simulated sentences | 68% | Synthetic pairs from back-transliterated Wikipedia sentences, mostly Roman → Hindi; 30% of the Roman → Hindi inputs are augmented with rule-based chat-spelling noise (`dekh` → `dkh`) |
| Single words | 23% | Both directions |
| Real sentence pairs | 9% | Dakshina's dev sentences without the held-out ones, with more of them in the last fifth of training |

- **Idea for Full:** take real Hindi sentences from Wikipedia and give every word a likely Roman spelling.
- **Split:** words from the train split, sentences from the dev split, with 500 held out for validation.
- **Helpers (Full):** a letter model and word counts correct Gemma's words.

**Hyperparameters**

| | LoRA (final) | Full |
|---|---|---|
| Method | LoRA: rank 32, alpha 64, dropout 0.1 | Full fine-tuning, token embeddings frozen |
| Trainable parameters | 26 million | 698 million |
| Training examples | About 123,000 per epoch | 2,399,748 |
| Epochs | 3 | 1 |
| Batch size | 64 examples | About 320 examples (16,384 tokens) |
| Optimizer | AdamW, weight decay 0.01 | AdamW, weight decay 0.01 |
| Peak learning rate | 2e-4 | 1e-4 |
| Schedule | 3% warm-up, cosine decay | 300 warm-up steps, linear decay |
| Gradient clipping | 1.0 | 1.0 |
| Precision | fp32 | bf16 mixed precision |

## Chat text scenario

| Roman → Hindi, WER ↓ | LoRA (final) | Full alone | Full + helpers |
|---|---|---|---|
| 30 messages as typed: `kl mil rhe h kya bro, 5 bje?` | 16.8 | **10.4** | 14.4 |
| Fully right | 8 | **12** | 11 |
| The same messages, clean spelling | 10.4 | **5.4** | 6.9 |
| 50 slang and very short messages | 19.8 | **12.8** | 15.5 |
| Validation sentences, shortened by our rules | 17.8 | 9.8 | **9.5** |

- LoRA reads many short forms, and Full does better, but neither is optimal yet
-  The original dataset lacked this kind of text, so we had to augment the existing data
- **Helpers:** made Full's results worse, because they don't know slang and sometimes change a right answer

| Where it breaks | Example (from Full) | What we would do | What we would need |
|---|---|---|---|
| Abbreviations | `500 rs` → 500 रूस, not रुपये | Add them to the spelling rules | A list with their full words |
| English words and names | `exam` → एकं, not एग्जाम | Add them to the training words | Pairs with their usual Hindi spelling |
| Two readings | `kha h tu?` → कहा है तू, not कहाँ | Train on more short messages | Real conversations |
| Slang that the helpers change | `mt kr yr` → मत कर या, not यार | Trust the helpers less on short words | Real chat messages for tuning |

Scores: [LoRA (final)](results/hinglishify-gemma-3-1b-lora/report.md). Every answer of Full: [with helpers](results/hinglishify-gemma-3-1b-full/chat/roman_to_hindi.md), [without helpers](results/hinglishify-gemma-3-1b-full/chat-without-helpers/roman_to_hindi.md), [slang](results/hinglishify-gemma-3-1b-full/slang/roman_to_hindi.md).

## Common errors and limitations

Counted on Full + helpers' validation answers. LoRA makes more errors, mostly on new words too.

| Error | Examples |
|---|---|
| **New words** (not in Dakshina's own training pairs) cause most errors: 170 of 184 (Roman → Hindi), 108 of 125 (Hindi → Roman) | `vyakhakar` → व्याखाकर, not व्याख्याकार |
| **One character off:** 107 of 184 and 80 of 125 | गलतफहमी → `galatefahmi`, not `galatfahmi` |
| **Only vowel signs, nasals or vowels are wrong:** 106 of 184 and 80 of 125 | `sivana` → सिवना, not सिवाना |
| **A familiar word instead of the right one** | `din` → दिन, not दीन. `bagavati` → भगवती, not बगावती |
| **English words written by sound** | कंज्यूमर → `kanjumor`, not `consumer` |


Some "errors" are fair: `orlando` → ऑरलैंडो, where Dakshina has only ओरलैंडो.

## Future steps

1. Collect a real chat dataset and train on it
2. Tune the helpers on real messages, separate from validation.(current data is small)
3. Post-training, on chat messages and whole sentences:
   - **DPO:** learn from pairs of a right answer and the model's own wrong one. A first try on single words gave no clear gain.
   - **RL (such as GRPO):** reward answers by how few characters are wrong, so the model trains on the score we report.
4. Try ByT5-Small, which reads bytes instead of word pieces.

**What is missing:** only Hindi is trained, the chat messages are few and not from real chats, and the script that collected LoRA's spellings for Full's training data is not included.

## Project structure

```
hinglishify/
├── prepare_g.py                  Full: training data
├── train_g.py                    Full: training
├── make_pairs.py                 LoRA: extra training pairs
├── train.py                      LoRA: training
├── transliterate.py              Inference on any text
├── apply_helpers.py              Adds the helpers to saved answers
├── evaluate.py                   Scores and reports
├── chat.py                       Chat tests
├── translit/                     Shared code: cleaning, data, prompts, helpers, metrics
├── data/
│   └── hi/generated/pairs.tsv    LoRA's generated pairs
├── chat_messages/                Chat messages with expected answers
│   └── new_slang/                Slang and very short messages
├── notebooks/
│   ├── hinglishify-gemma-3-1b-lora.ipynb
│   └── optimisation_test.ipynb   16-bit, 8-bit and 4-bit versions
├── huggingface/
│   ├── model_card.md             Full's page
│   ├── model_card_lora.md        LoRA's page (final model)
│   ├── publish.py                Uploads the model and the demo
│   └── space/                    Demo app
├── results/
│   ├── hinglishify-gemma-3-1b-full/
│   ├── hinglishify-gemma-3-1b-lora/
│   ├── original-gemma/
│   └── pair_review/              200 hand-labelled pairs
├── README.md
└── requirements.txt
```

## What AI wrote

I used AI coding tools throughout. It wrote most of the code and text in this repository. I planned the implementation, chose the direction and the final model, and ran most of the training and scoring. Custom AI observability layer for logging. ML lifecycle practices and skills.md for proper leverage.

I manually labelled the 200 sentence pairs for back-transliteration, and proposed the chat edge cases.

## Data and licences

Dakshina (Roark et al., 2020) is licensed under CC BY-SA 4.0, and its Hindi sentences come from Wikipedia. `data/hi/generated/pairs.tsv` is derived from it and has the same licence. The base model is under the Gemma Terms of Use.
