# HINGLISHIFY

**Roman ↔ Hindi transliteration with Gemma 3 1B**

One small model that writes Hindi in Roman letters and Roman letters in Hindi:

```
kal mil rahe hain kya bro, 5 baje?   →   कल मिल रहे हैं क्या ब्रो, 5 बजे?
कल 5 बजे मिलते हैं                       →   kal 5 baje milte hain
```

It is `google/gemma-3-1b-it`, fine-tuned with LoRA on the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina). The final model is **run C**.

## How it works

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart TB
    W["Word lists<br/>train split"]:::data
    S["Sentences<br/>dev split"]:::data
    K["Hindi Wikipedia text<br/>train split"]:::data
    D["Word lists<br/>dev split"]:::held
    T["Words and sentences<br/>test split"]:::held

    B["Back-transliteration<br/>Roman side written by run B"]:::step
    R["Training rows<br/>103,666 per pass, both directions"]:::step
    V["Validation<br/>500 words and 508 sentences per direction"]:::held
    L["LoRA fine-tuning<br/>Gemma 3 1B, 2 passes"]:::step
    F["Final model<br/>run C, step 2,835"]:::out
    E["Final scores<br/>original Gemma vs run C"]:::out

    W --> R
    S -->|"rest"| R
    S -->|"500 distinct sentences held out"| V
    D --> V
    K --> B --> R
    R --> L --> F --> E
    V -->|"chooses the best step"| F
    T -->|"scored once"| E

    classDef data fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef step fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    classDef held fill:#fef3c7,stroke:#d97706,color:#0f172a
    classDef out fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef drop fill:#f1f5f9,stroke:#94a3b8,color:#334155
```

Blue is training data, yellow is held-out data that never trains the model, purple is a step, and green is a result.

## Results

**Test set, scored once,** after the model and all settings were fixed on validation: 4,442 Roman and 2,500 Hindi words, and 5,000 sentences per direction.

| | Metric | Original Gemma, instructions | Original Gemma, 5 examples | Run C | **Run C + word counts (final)** |
|---|---|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 6.9 | 11.7 | 39.2 | **50.1** |
| | CER ↓ | 62.2 | 47.9 | 22.0 | **18.2** |
| Hindi → Roman words | Exact match ↑ | 5.6 | 27.8 | **63.7** | same |
| | CER ↓ | 81.9 | 29.8 | **10.3** | same |
| Roman → Hindi sentences | WER ↓ | 89.7 | 94.4 | **19.3** | same |
| | CER ↓ | 73.3 | 77.6 | **10.8** | same |
| Hindi → Roman sentences | WER ↓ | 96.2 | 77.8 | **27.8** | same |
| | CER ↓ | 76.3 | 56.4 | **8.3** | same |

All numbers are percentages. Every gain over the original Gemma with 5 examples is clear (its 95% interval does not include 0). Intervals are in [the test report](results/test/test-report.md).

**Test agrees with validation.** Validation had 500 words and 508 sentences per direction, never used for training.

| Final model | Validation | Test |
|---|---|---|
| Roman → Hindi words, exact | 48.8 | 50.1 |
| Hindi → Roman words, exact | 66.4 | 63.7 |
| Roman → Hindi sentences, WER | 17.9 | 19.3 |
| Hindi → Roman sentences, WER | 27.8 | 27.8 |

**New words are still the weak point.** Inside test sentences, only 23.1% of the Hindi words that training never contained come out right from Roman, and 36.0% in the other direction. The original Gemma with 5 examples gets 4.6% and 13.1%.

The sections below use validation, where all choices were made. A dictionary baseline and the other runs are in [the validation report](results/validation/val-report.md).

**How answers are scored**
- Any romanization that Dakshina lists for a word counts as correct. CER uses the closest one. Sentences have one reference.
- Capitals and punctuation are ignored in these numbers. The report also has a strict view that counts punctuation. It barely changes the picture: on test, the final model's sentence WER is 19.9 and 28.2.
- CER and WER are our own short code, because a word can have several correct spellings. They were checked against the `jiwer` library on the 2,016 validation answers.
- The only cleaning of model output is taking its first non-empty line, the same for every model.

**Read the word counts column with care.** Dakshina's word lists come from Wikipedia, and so do the counts, so this test suits them. Expect a smaller gain on real chat.

## Data preparation

**1. Clean the text.** Training, inference and scoring use the same functions, in `translit/normalize.py`.

| | Hindi | Roman |
|---|---|---|
| One standard Unicode form (NFC), single spaces, no invisible characters | yes | yes |
| Hindi digits become 0 to 9 (५ → 5) | yes | |
| Lower case | | yes |

Punctuation stays in the training text. It is only ignored when scoring.

**2. Keep held-out text out.**
- Words train on the train split. Sentences train on the dev split, with 500 distinct sentences held out for validation.
- Only the separate dev and test files are read, because Dakshina's plain `rejoined.tsv` mixes the two.
- Dev sentences that also appear in the test set are dropped.
- No generated pair contains a word from the dev or test lists, or a validation or test sentence. Training stops if one does.

**3. Build the rows.**
- Every sentence pair gives two rows, one per direction.
- A word with several answers keeps the one that most annotators gave.
- A Roman word listed for 5 or more Hindi words is left out of Roman → Hindi, because it has no clear answer.
- Sentences change on each pass: some are cut to a shorter piece, and some Roman words get another listed spelling.
- New words come from [back-transliteration](#run-c-the-final-model), explained below.

**4. Make the prompt.** Each row becomes one chat turn, and the loss counts only the answer:

```
User:  Roman to Hindi: kal milte hain
Model: कल मिलते हैं
```

## Run C, the final model

**The problem it solves.** Two earlier runs were weak on Hindi words they had never seen. More practice on the same words did not help: run B memorised them. The model needed new words.

**The idea: back-transliteration.** Take real Hindi sentences with new words from Dakshina's Wikipedia training text, and let our own model (run B) write the Roman side. Use those pairs for Roman → Hindi only, so the answer the model learns is always real Hindi, never machine output.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart LR
    A["26,000 real Hindi sentences<br/>each with an unseen word"]:::data
    B["Run B writes<br/>the Roman side"]:::step
    C{"Does every word<br/>sound like its<br/>Hindi word?"}:::step
    P["6,262 pairs<br/>Roman → Hindi only"]:::out
    X["19,738 rejected"]:::drop
    H["My review of 100<br/>93 acceptable, 7 not"]:::held

    A --> B --> C
    C -->|"yes"| P
    C -->|"no"| X
    P -.->|"random sample"| H

    classDef data fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef step fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    classDef held fill:#fef3c7,stroke:#d97706,color:#0f172a
    classDef out fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef drop fill:#f1f5f9,stroke:#94a3b8,color:#334155
```

The filter compares consonants first, then vowels and nasals. A spelling that a person used in Dakshina's training data is always allowed.

The filter is strict because the first two versions let wrong spellings through. My reviews are in [results/pair_review](results/pair_review).

**What one pass contains (103,666 rows)**

| Rows | Source |
|---|---|
| 66,337 single words | Dakshina train word lists, both directions |
| 10,681 more words | Taken from the training sentences |
| 17,756 sentences | Dakshina dev sentences, two versions each: shorter pieces and other listed spellings |
| 5,761 words and 3,131 sentences | The generated pairs, half of the sentences in each pass |

**Settings.** LoRA rank 32, alpha 64, dropout 0.1, on attention and feed-forward layers (2.5% of the weights). Learning rate 2e-4 with 3% warm-up and a cosine to zero, batch 64, fp32. Two passes, 3,238 steps, about 2 h 35 min on one Kaggle T4. The best model (step 2,835) is chosen by accuracy on validation, not by loss, because loss picked the wrong model in run A. [The executed notebook](notebooks/run_c_executed.ipynb) has the full log.

**Two fixes when it answers, without training**
1. **No repeated marks.** The model once wrote the same dot 424 times. It can no longer write the same vowel sign or dot twice in a row.
2. **Word counts for single Roman words.** A single word has no context. The model gives 4 answers, and how often each is used in Hindi Wikipedia helps to choose: `ghumti` → घूमती, not घुमती. The weight (0.55 model, 0.45 frequency) was chosen on 1,000 other dev words.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart LR
    Q{"What is<br/>the input?"}:::step
    N["Hindi text"]:::data
    R["Roman sentence"]:::data
    M["Single Roman word"]:::data
    G["Model writes 1 answer"]:::step
    G4["Model writes 4 answers"]:::step
    P["Word counts help to choose<br/>0.55 model + 0.45 frequency"]:::step
    Z1["Roman answer"]:::out
    Z2["Hindi answer"]:::out
    G2["Model writes 1 answer"]:::step

    Q --> N --> G --> Z1
    Q --> R --> G2 --> Z2
    Q --> M --> G4 --> P --> Z2

    classDef data fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef step fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    classDef held fill:#fef3c7,stroke:#d97706,color:#0f172a
    classDef out fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef drop fill:#f1f5f9,stroke:#94a3b8,color:#334155
```

Fix 1 works every time the model writes. Fix 2 is the branch for single Roman words.

### Compared with the other runs (validation)

| | Idea | Roman → Hindi words, exact | Mean CER of the four groups |
|---|---|---|---|
| A | Words once, sentences 4 times | 36.0 | 13.39 |
| B | Sentences vary, extra words, 4 passes | 33.4 | 13.70 |
| **C** | **New words from generated pairs** | **39.0** | **12.13** |
| **C + both fixes** | | **48.8** | **11.18** |
| D + both fixes | C plus words rescued from rejected pairs | 47.6 | 11.80 |

D was not clearly different from C on any measure, so C stayed. Details, and every problem we hit, are in [EXPERIMENTS.md](EXPERIMENTS.md).

## Real chat text

30 messages per direction, in chat style. They were not used for training or for choosing the model.

| Roman → Hindi | Fully right | WER | CER |
|---|---|---|---|
| As typed: `kl mil rhe h kya bro, 5 bje?` | 3 of 30 | 33.7 | 15.8 |
| Same messages, clean spelling: `kal mil rahe hain kya bro, 5 baje?` | 13 of 30 | 9.4 | 4.8 |

| Hindi → Roman | Fully right | WER |
|---|---|---|
| Any usual spelling counts (`mein`, `men`, `me`) | 22 of 30 | 5.7 |

- **Shortened words are what breaks.** The same 84 words are 50% right as typed and 98% right when spelled out.
- **Why:** training never showed them. One training pass has `hai` 6,369 times but `h` 14 times, and `nahi` 474 times but `nhi` twice.
- **English words are the second gap,** even when spelled cleanly: `assignment` → असेम्बलमेंट.
- **To close the gaps:** shorten the Roman side of training sentences on purpose, add English words written in Hindi letters, and allow only Hindi letters in Hindi answers.

Every message and answer: [Roman → Hindi](results/chat/roman_to_hindi.md), [Hindi → Roman](results/chat/hindi_to_roman.md).

## Common errors

Counted on the final model's wrong single words in validation.

| Error | Examples |
|---|---|
| **Unseen words** cause most errors: 223 of 256 (Roman → Hindi), 142 of 168 (Hindi → Roman) | `bhaunra` → भूरा, not भौंरा |
| **Vowel signs and nasals.** 109 of the 256 have every consonant right | `jitane` → जीतने, not जितने |
| **One character off:** 103 of 256 and 95 of 168 | दामों → `dampon`, not `damon` |
| **Hidden vowels in Roman.** 91 of the 168 differ only in vowels | व्यवस्थापक → `vyavsthapak`, not `vyavasthapak` |
| **A familiar word instead of the right one** | `netvest` → नेटवर्क्स, असंख्य → `adhik` |
| **Word counts prefer a common word** (14 broken, 63 fixed) | `chintu` → चिंता, not चिंटू |
| **Loops in long answers.** Fix 1 stops repeated marks, not repeated phrases | seen once, in run D |

Some "errors" look like fair spellings that Dakshina does not list: `rifles` → राइफल्स, where it has only रायफल्स.

## Next steps

1. Train on shortened chat spellings, then test on messages collected from real people.
2. Add English words and names written in Hindi letters.
3. Train ByT5-Small, a byte-level model, on the same data and compare (see below).
4. Stop repeated phrases during generation.

### Why a byte-level model could do better

Transliteration works letter by letter, but Gemma does not read letters. Its tokenizer cuts words into pieces, and similar words are cut in different ways:

| Word | Gemma's pieces |
|---|---|
| घूमती | घ + ूम + ती |
| घुमती | घु + मती |
| `nahi` | nahi |
| `nhi` | n + hi |

The first two words differ by one vowel sign, yet share no piece. So the model has to learn the spelling of each piece from examples, which is hard for new words. That fits our main errors: unseen words and wrong vowel signs.

[ByT5](https://arxiv.org/abs/2105.13626) has no word pieces. It reads and writes the raw bytes of the text, so घूमती and घुमती differ only in the bytes of that one sign. Its paper tests this on Dakshina itself (single words, Roman to native script, 12 languages, dev set):

| Model | Size | Input | CER ↓ |
|---|---|---|---|
| mT5-Small | 300M | Word pieces | 20.7 |
| ByT5-Small | about 300M | Bytes | **9.8** |

ByT5-Small is also less than a third of the size of Gemma 3 1B.

- **Not tested here.** These numbers are an average over 12 languages, so they cannot be compared with our Hindi scores. They show that bytes helped when the size stayed the same.
- **The cost is length.** A Hindi letter takes 3 bytes, so long sentences become slow. The gain is also only shown for single words, and sentences need context too.
- **It would not fix chat spellings alone.** `nhi` and `kl` still need examples in training.

## Run it

You need access to [Gemma](https://huggingface.co/google/gemma-3-1b-it) on Hugging Face, and `HF_TOKEN` set.

```bash
pip install -r requirements.txt
python get_data.py                          # Hindi part of Dakshina, into data/hi
python train.py --out outputs/C             # run C is the default
python transliterate.py "kal milte hain" "नमस्ते दोस्त"
```

Rescore the saved answers without a GPU:

```bash
python evaluate.py report
python chat.py report
```

The full Kaggle run of the final model, with its outputs, is in [notebooks/run_c_executed.ipynb](notebooks/run_c_executed.ipynb).

## Project structure

```
HINGLISHIFY/
├── get_data.py                 1. Downloads the Hindi part of Dakshina
├── make_pairs.py               2. Back-transliteration: makes run C's extra pairs
├── train.py                    3. LoRA training with checkpoints, resume and early stopping
├── evaluate.py                 4. Answers, scores with intervals, and the report
├── chat.py                     5. The chat message tests
├── transliterate.py            6. The final model on any text
│
├── translit/                   Code shared by the scripts above
│   ├── normalize.py            All text cleaning, for training, inference and scoring
│   ├── data.py                 Reads and splits Dakshina, and keeps held-out text out
│   ├── sounds.py               Checks that a Roman word sounds like its Hindi word
│   ├── pairs.py                Chooses and filters the generated pairs
│   ├── recipes.py              The training rows of runs A, B and C
│   ├── prompts.py              The prompt format
│   ├── generate.py             Loads the model and generates answers
│   ├── rerank.py               Chooses between answers with word counts
│   ├── metrics.py              Exact match, CER, WER and intervals
│   └── baselines.py            Prompts for the original Gemma, and the dictionary baseline
│
├── data/hi/generated/pairs.tsv The generated pairs of run C (already made)
├── chat_messages/              30 chat messages per direction, with expected answers
├── notebooks/
│   └── run_c_executed.ipynb    The real training run of run C, with its outputs
│
├── huggingface/
│   ├── model_card.md           The page of the published model
│   ├── publish.py              Merges the final weights, checks them, and uploads
│   └── space/                  The demo app
│
├── results/
│   ├── test/                   Final test scores
│   ├── validation/             Every model's answers on validation, and the report
│   ├── chat/                   Every chat message with the model's answer
│   └── pair_review/            The 200 hand-labelled pairs
│
├── EXPERIMENTS.md              Runs A to D, and every problem we hit
└── requirements.txt
```

## What is missing

- **Hindi only.** Telugu and other Dakshina languages are not trained.
- **The chat messages are few,** and not collected from real chats.

## What AI wrote

I used Claude (Claude Code) throughout. It wrote most of the code and the text in this repository. I proposed the 60 chat messages (edge cases) and their expected answers, and helped to read the results. I chose the direction at each step and the final model, ran the training and scoring on Kaggle, and reviewed and manually labelled the 200 generated pairs by hand for back-transliteration.

## Data and licences

Dakshina (Roark et al., 2020) is licensed under CC BY-SA 4.0, and its Hindi sentences come from Wikipedia. `data/hi/generated/pairs.tsv` is derived from it and has the same licence. The base model is under the Gemma Terms of Use.
