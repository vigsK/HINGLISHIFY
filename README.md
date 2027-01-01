# HINGLISHIFY

**Roman ↔ Hindi transliteration with Gemma 3 1B.** One small model, both directions:

```
yr koi jugaad kr de, kl tk chahiye   →   यार कोई जुगाड़ कर दे, कल तक चाहिए
कल 5 बजे मिलते हैं                       →   kal 5 baje milte hain
```

- **Final model:** [Hinglishify-Gemma-3-1B-Full](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-full) ("Full"), used with two small helpers
- **Smaller model:** [Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora) ("LoRA")
- **Demo:** [Hugging Face Space](https://huggingface.co/spaces/kv590/hinglishify). Sign in first: visitors who are not signed in get only a few answers a day
- **Data:** the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina)
- **All the details:** [EXPERIMENTS.md](EXPERIMENTS.md)

## How it works

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart TB
    K["Hindi Wikipedia text<br/>train split"]:::data
    W["Word lists<br/>train split"]:::data
    S["Sentences<br/>dev split"]:::data
    V["Validation<br/>500 words and 508 sentences per direction"]:::held
    T["Test split<br/>16,942 questions"]:::held

    B["Back-transliteration<br/>every word gets a likely Roman spelling"]:::step
    R["2.4 million training rows<br/>read once, both directions"]:::step
    G["Full fine-tuning<br/>Gemma 3 1B, 698 million weights"]:::step
    M["Hinglishify-Gemma-3-1B-Full<br/>step 6,606"]:::out
    H["Helpers<br/>letter model + word counts"]:::step
    F["Final system<br/>Full + helpers"]:::out
    E["Final scores"]:::out

    K --> B --> R
    W --> B
    W --> R
    S -->|"rest"| R
    S -->|"500 distinct sentences held out"| V
    R --> G --> M --> F
    W --> H
    K --> H --> F
    V -->|"chooses the best step and the system"| F
    F --> E
    T -->|"scored once"| E

    classDef data fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef step fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    classDef held fill:#fef3c7,stroke:#d97706,color:#0f172a
    classDef out fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef drop fill:#f1f5f9,stroke:#94a3b8,color:#334155
```

Blue: training data. Yellow: held-out data, never trained on. Purple: a step. Green: a result.

## Results

Dakshina's Hindi test set, all 16,942 questions, in percent:

| | Metric | Original Gemma, no examples | Original Gemma, 5 examples | LoRA | Full alone | **Full + helpers (final)** |
|---|---|---|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 6.9 | 11.7 | 47.7 | 46.1 | **65.8** |
| | CER ↓ | 62.2 | 47.9 | 19.3 | 15.8 | **9.8** |
| Hindi → Roman words | Exact match ↑ | 5.6 | 27.8 | 63.2 | 71.6 | **75.8** |
| | CER ↓ | 81.9 | 29.8 | 10.1 | 7.2 | **5.5** |
| Roman → Hindi sentences | WER ↓ | 89.7 | 94.4 | 15.8 | 9.5 | **8.9** |
| | CER ↓ | 73.3 | 77.6 | 7.9 | 3.6 | **3.3** |
| Hindi → Roman sentences | WER ↓ | 96.2 | 77.8 | 29.0 | **24.2** | **24.2** |
| | CER ↓ | 76.3 | 56.4 | 8.8 | 6.5 | **6.2** |

- **Scoring:** any romanization that Dakshina lists is correct; capitals and punctuation are ignored.
- **Test set:** never used for training or settings, but LoRA's test scores were known before Full was designed.
- **Helpers:** part of the gain is theirs; on validation, LoRA with helpers comes close.
- **Reports:** [final system](results/hinglishify-gemma-3-1b-full/test-report.md), [original Gemma](results/original-gemma/test-report.md), [more about these scores](EXPERIMENTS.md#more-about-the-test-scores).

## Data and training

Full's 2,399,748 training rows:

| Rows | Share | Source |
|---|---|---|
| Simulated sentences | 68% | Wikipedia sentences, mostly Roman → Hindi. 30% of those are in chat spelling: `dekh` → `dkh` |
| Single words | 23% | Both directions |
| Real sentence pairs | 9% | Dakshina's dev sentences without the held-out ones, with more of them in the last fifth of training |

- **Idea:** take real Hindi sentences from Wikipedia and give every word a likely Roman spelling.
- **Split:** words from the train split, sentences from the dev split, with 500 held out for validation.
- **Training:** all layers, one pass, 3 h 24 min on an A100; the best step was chosen on validation.
- **Helpers:** a letter model and word counts correct Gemma's words ([how they work](EXPERIMENTS.md#the-helpers)).
- **More:** [data preparation](EXPERIMENTS.md#data-preparation), [training](EXPERIMENTS.md#how-full-was-trained), [8-bit and 4-bit versions](EXPERIMENTS.md#smaller-versions-of-full-quantisation).

## Real chat text

| Roman → Hindi, WER ↓ | LoRA | Full alone | Full + helpers (final) |
|---|---|---|---|
| 30 messages as typed: `kl mil rhe h kya bro, 5 bje?` | 16.8 | **10.4** | 14.4 |
| Fully right | 8 | **12** | 11 |
| The same messages, clean spelling | 10.4 | **5.4** | 6.9 |
| 50 slang and very short messages | 19.8 | **12.8** | 15.5 |
| Validation sentences, shortened by our rules | 17.8 | 9.8 | **9.5** |

- **How does it do?** Better than LoRA, but far from solved
- **Why?** The original dataset lacked this kind of text, so we had to augment the existing data
- **Helpers:** made results worse, because they don't know slang and sometimes change a right answer
- **Not a blind test:** we had read these messages while building the models

| Where it breaks | Example | What we would do | What we would need |
|---|---|---|---|
| Abbreviations | `500 rs` → 500 रूस, not रुपये | Add them to the spelling rules | A list with their full words |
| English words and names | `exam` → एकं, not एग्जाम | Add them to the training words | Pairs with their usual Hindi spelling |
| Two readings | `kha h tu?` → कहा है तू, not कहाँ | Train on more short messages | Real conversations |
| Slang that the helpers change | `mt kr yr` → मत कर या, not यार | Trust the helpers less on short words | Real chat messages for tuning |

Every answer: [final system](results/hinglishify-gemma-3-1b-full/chat/roman_to_hindi.md), [without helpers](results/hinglishify-gemma-3-1b-full/chat-without-helpers/roman_to_hindi.md), [slang](results/hinglishify-gemma-3-1b-full/slang/roman_to_hindi.md). [More about the chat tests](EXPERIMENTS.md#more-about-real-chat-text).

## Common errors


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
3. Post-training, on chat messages and whole sentences ([plan and first try](EXPERIMENTS.md#post-training-dpo-and-rl)):
   - **DPO:** learn from pairs of a right answer and the model's own wrong one. A first try on single words gave no clear gain.
   - **RL (such as GRPO):** reward answers by how few characters are wrong, so the model trains on the score we report.
4. Try ByT5-Small, which reads bytes instead of word pieces: [why it could do better](EXPERIMENTS.md#why-a-byte-level-model-could-do-better).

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

[Train the models again](EXPERIMENTS.md#train-the-models-again).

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
├── EXPERIMENTS.md                All the details
├── README.md
└── requirements.txt
```

[Every file](EXPERIMENTS.md#every-file).

## What AI wrote

I used Claude Code throughout. It wrote most of the code and text in this repository. I planned the implementation, chose the direction and the final model, and ran most of the training and scoring.

I manually labelled the 200 sentence pairs for back-transliteration, and proposed the chat edge cases.

## Data and licences

Dakshina (Roark et al., 2020) is licensed under CC BY-SA 4.0, and its Hindi sentences come from Wikipedia. `data/hi/generated/pairs.tsv` is derived from it and has the same licence. The base model is under the Gemma Terms of Use.
