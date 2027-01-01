# HINGLISHIFY

**Roman ↔ Hindi transliteration with Gemma 3 1B.**

```
yr koi jugaad kr de, kl tk chahiye   →   यार कोई जुगाड़ कर दे, कल तक चाहिए
कल 5 बजे मिलते हैं                       →   kal 5 baje milte hain
```

- **Final model:** [Hinglishify-Gemma-3-1B-Full](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-full) ("Full")
- **Smaller model:** [Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora) ("LoRA")
- **Demo:** [Hugging Face Space](https://huggingface.co/spaces/kv590/hinglishify) (no account required)
- **Data:** the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina)

## Architecture Overview

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 70, "rankSpacing": 60, "padding": 18, "wrappingWidth": 320}, "themeVariables": {"fontSize": "18px"}}}%%
flowchart TB
    D["<b>Dakshina Hindi</b><br/>words, sentences, Wikipedia text"]:::data
    R["<b>2.4 million training rows</b><br/>Wikipedia words get Roman spellings"]:::step
    G["<b>Fine-tune Gemma 3 1B</b><br/>all layers, both directions"]:::step
    H["<b>Helpers</b><br/>letter model + word counts"]:::step
    V["<b>Validation</b><br/>held out"]:::held
    F["<b>Final system</b><br/>Full + helpers"]:::out
    T["<b>Test split</b><br/>16,942 questions"]:::held
    E["<b>Final scores</b>"]:::out

    D --> R --> G --> F --> E
    D --> H --> F
    V -->|"chooses"| F
    T -->|"scored once"| E

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#0f172a
    classDef step fill:#f8fafc,stroke:#94a3b8,stroke-width:2px,color:#0f172a
    classDef held fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#0f172a
    classDef out fill:#f8fafc,stroke:#94a3b8,stroke-width:2px,color:#0f172a
```

## Results

![Comparison Benchmark](results/test-scores.png)

**Compared with industry models**

![Published scores of other models on Roman to Hindi words](results/industry-comparison.png)

- **Sources:** published Dakshina scores, not run by us: [IndicXlit](https://aclanthology.org/2023.findings-emnlp.4/), [GPT, Gemma 3 27B and Mistral](https://arxiv.org/abs/2505.19851). We found none for Hindi → Roman.


<details>
<summary><b>All numbers, with the original Gemma and character error rate (CER)</b></summary>

| | Metric | Original Gemma, no examples | Original Gemma, 5 examples | LoRA alone | Full alone | **Full + helpers (final)** |
|---|---|---|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 6.9 | 11.7 | 36.3 | 46.1 | **65.8** |
| | CER ↓ | 62.2 | 47.9 | 22.6 | 15.8 | **9.8** |
| Hindi → Roman words | Exact match ↑ | 5.6 | 27.8 | 63.2 | 71.6 | **75.8** |
| | CER ↓ | 81.9 | 29.8 | 10.1 | 7.2 | **5.5** |
| Roman → Hindi sentences | WER ↓ | 89.7 | 94.4 | 15.8 | 9.5 | **8.9** |
| | CER ↓ | 73.3 | 77.6 | 7.9 | 3.6 | **3.3** |
| Hindi → Roman sentences | WER ↓ | 96.2 | 77.8 | 29.0 | **24.2** | **24.2** |
| | CER ↓ | 76.3 | 56.4 | 8.8 | 6.5 | **6.2** |

Dakshina's Hindi test set, 16,942 questions, in percent. ↑ higher is better, ↓ lower is better.

</details>

- **Scoring:** any romanization that Dakshina lists is correct; capitals and punctuation are ignored.
- **Test set:** never used for training or settings, but LoRA's test scores were known before Full was designed.
- **Helpers:** part of the gain is theirs; on validation, LoRA with helpers comes close.
- **Reports:** [final system](results/hinglishify-gemma-3-1b-full/test-report.md), [original Gemma](results/original-gemma/test-report.md), [LoRA](results/hinglishify-gemma-3-1b-lora/test-report.md).

## Data and training

Full's 2,399,748 training rows:

| Rows | Share | Source |
|---|---|---|
| Simulated sentences | 68% | Synthetic pairs from back-transliterated Wikipedia sentences, mostly Roman → Hindi; 30% of the Roman → Hindi inputs are augmented with rule-based chat-spelling noise (`dekh` → `dkh`) |
| Single words | 23% | Both directions |
| Real sentence pairs | 9% | Dakshina's dev sentences without the held-out ones, with more of them in the last fifth of training |

- **Idea:** take real Hindi sentences from Wikipedia and give every word a likely Roman spelling.
- **Split:** words from the train split, sentences from the dev split, with 500 held out for validation.
- **Helpers:** a letter model and word counts correct Gemma's words.
- **8-bit and 4-bit versions:** [notebook](notebooks/optimisation_test.ipynb).

**Hyperparameters**

| | LoRA | Full |
|---|---|---|
| Method | LoRA: rank 32, alpha 64, dropout 0.1 | Full fine-tuning, token embeddings frozen |
| Trainable parameters | 26 million | 698 million |
| Training examples | About 123,000 per epoch | 2,399,748 |
| Epochs | 3 | 1 |
| Batch size | 64 examples | 16,384 tokens |
| Optimizer | AdamW, weight decay 0.01 | AdamW, weight decay 0.01 |
| Peak learning rate | 2e-4 | 1e-4 |
| Schedule | 3% warm-up, cosine decay | 300 warm-up steps, linear decay |
| Gradient clipping | 1.0 | 1.0 |
| Precision | fp32 | bf16 mixed precision |
| Total steps | 5,787 | 7,513 |
| Best checkpoint (validation CER) | Step 4,347 | Step 6,606 |
| GPU | Colab T4, L4 | A100 40 GB, 3 h 24 min |

## Chat text scenario

| Roman → Hindi, WER ↓ | LoRA | Full alone | Full + helpers (final) |
|---|---|---|---|
| 30 messages as typed: `kl mil rhe h kya bro, 5 bje?` | 16.8 | **10.4** | 14.4 |
| Fully right | 8 | **12** | 11 |
| The same messages, clean spelling | 10.4 | **5.4** | 6.9 |
| 50 slang and very short messages | 19.8 | **12.8** | 15.5 |
| Validation sentences, shortened by our rules | 17.8 | 9.8 | **9.5** |

- Better than LoRA, but far from solved
-  The original dataset lacked this kind of text, so we had to augment the existing data
- **Helpers:** made results worse, because they don't know slang and sometimes change a right answer

| Where it breaks | Example | What we would do | What we would need |
|---|---|---|---|
| Abbreviations | `500 rs` → 500 रूस, not रुपये | Add them to the spelling rules | A list with their full words |
| English words and names | `exam` → एकं, not एग्जाम | Add them to the training words | Pairs with their usual Hindi spelling |
| Two readings | `kha h tu?` → कहा है तू, not कहाँ | Train on more short messages | Real conversations |
| Slang that the helpers change | `mt kr yr` → मत कर या, not यार | Trust the helpers less on short words | Real chat messages for tuning |

Every answer: [final system](results/hinglishify-gemma-3-1b-full/chat/roman_to_hindi.md), [without helpers](results/hinglishify-gemma-3-1b-full/chat-without-helpers/roman_to_hindi.md), [slang](results/hinglishify-gemma-3-1b-full/slang/roman_to_hindi.md).

## Common errors and limitations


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

**What is missing:** only Hindi is trained, and the chat messages are few and not from real chats.

## Run it

```bash
pip install -r requirements.txt
python transliterate.py "yr koi jugaad kr de" "नमस्ते दोस्त"      # about 2 GB, downloaded once
```

Rescore the saved answers, without a GPU. The first command reads a 2 GB archive and keeps only the Hindi part:

```bash
mkdir -p data && curl -L https://storage.googleapis.com/gresearch/dakshina/dakshina_dataset_v1.0.tar | tar -xf - -C data --strip-components=1 dakshina_dataset_v1.0/hi
python evaluate.py report --out results/hinglishify-gemma-3-1b-full --compare full-helpers full-final      # validation
python chat.py report --out results/hinglishify-gemma-3-1b-full/chat
```

<details>
<summary><b>Train the models again</b></summary>

Train Full again. You need access to [Gemma](https://huggingface.co/google/gemma-3-1b-it) on Hugging Face, `HF_TOKEN` set, and about 30 GB of GPU memory:

```bash
python prepare_g.py letters                                 # Roman spellings from the letter model
python prepare_g.py table                                   # people's spellings first, then a mix of the two
python prepare_g.py shards                                  # 2.4 million rows, as tokens
python train_g.py --shards outputs/g-data --out outputs/full --lr 1e-4
python evaluate.py predict --name full --model outputs/full/best
python evaluate.py candidates --name full --model outputs/full/best
python apply_helpers.py --name full
```

The `table` step also needs LoRA's spellings (`gemma.tsv`). The script that collected them is not in this repository.

Train LoRA again. Its generated pairs are already in `data/hi/generated/pairs.tsv`:

```bash
python -m translit.everyday                                 # everyday sentences from Wikipedia
python train.py --out outputs/lora
```

</details>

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
│   ├── model_card_lora.md        LoRA's page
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

I used Ai coding tools throughout. It wrote most of the code and text in this repository. I planned the implementation, chose the direction and the final model, and ran most of the training and scoring. Custom AI obsrevability layer for logging. ML lifecycle practices and skills.md for proper leverage.

I manually labelled the 200 sentence pairs for back-transliteration, and proposed the chat edge cases.

## Data and licences

Dakshina (Roark et al., 2020) is licensed under CC BY-SA 4.0, and its Hindi sentences come from Wikipedia. `data/hi/generated/pairs.tsv` is derived from it and has the same licence. The base model is under the Gemma Terms of Use.
