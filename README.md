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


| | Metric | Original Gemma | **Run C (final)** |
|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 6.9 | **50.1** |
| | CER ↓ | 62.2 | **18.2** |
| Hindi → Roman words | Exact match ↑ | 5.6 | **63.7** |
| | CER ↓ | 81.9 | **10.3** |
| Roman → Hindi sentences | WER ↓ | 89.7 | **19.3** |
| | CER ↓ | 73.3 | **10.8** |
| Hindi → Roman sentences | WER ↓ | 96.2 | **27.8** |
| | CER ↓ | 76.3 | **8.3** |

All numbers are percentages. The original Gemma gets written instructions and no examples. Every gain over it is clear (the 95% intervals do not overlap). Intervals are in [the test report](results/test/test-report.md).

| Final model | Validation | Test |
|---|---|---|
| Roman → Hindi words, exact | 48.8 | 50.1 |
| Hindi → Roman words, exact | 66.4 | 63.7 |
| Roman → Hindi sentences, WER | 17.9 | 19.3 |
| Hindi → Roman sentences, WER | 27.8 | 27.8 |

**New words are still the weak point.** Inside test sentences, only 23.1% of the Hindi words that training never contained come out right from Roman, and 36.0% in the other direction. The original Gemma gets 5.7% and 6.9%.

The sections below use validation, where all choices were made. A dictionary baseline and the other runs are in [the validation report](results/validation/val-report.md).

**How answers are scored**
- Any romanization that Dakshina lists for a word counts as correct. CER uses the closest one. Sentences have one reference.
- Capitals and punctuation are ignored in these numbers. The report also has a strict view that counts punctuation. It barely changes the picture: on test, the final model's sentence WER is 19.9 and 28.2.
- CER and WER are our own short code, because a word can have several correct spellings. They were checked against the `jiwer` library on the 2,016 validation answers.
- The only cleaning of model output is taking its first non-empty line, the same for every model.

**Word counts help with single Roman words only.** They raise exact match from 39.2 to 50.1, and lower CER from 22.0 to 18.2, without more training. Dakshina's word lists come from Wikipedia, and so do the counts, so this test suits them. Expect a smaller gain on real chat.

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

**Settings**

| Setting | Value |
|---|---|
| LoRA | Rank 32, alpha 64, dropout 0.1 |
| Layers trained | Attention and feed-forward (2.5% of the weights). The rest of Gemma is frozen |
| Optimizer | AdamW, weight decay 0.01, gradients clipped at 1.0 |
| Learning rate | 2e-4, with 3% warm-up, then a cosine fall to zero |
| Batch size | 64 |
| Length | 2 passes, 3,238 steps |
| Longest row | 256 tokens (66 of 103,666 rows were longer and left out) |
| Accuracy checks | Every quarter pass. Training stops after 4 checks in a row with no new best |
| Number format | fp32 |
| Random seed | 13 |
| Hardware | One Kaggle T4, about 2 h 35 min |

The best model (step 2,835) is chosen by accuracy on validation, not by loss, because loss picked the wrong model in run A. [The executed notebook](notebooks/run_c_executed.ipynb) has the full log.

**Two fixes when it answers, without training**
1. **No repeated marks.** The model once wrote the same dot 424 times. It can no longer write the same vowel sign or dot twice in a row.
2. **Word counts for single Roman words.** A single word has no context. The model gives 4 answers, and how often each is used in Hindi Wikipedia helps to choose: `ghumti` → घूमती, not घुमती. The weight (0.55 model, 0.45 frequency) was chosen on 1,000 other dev words. This is n-best reranking with linear interpolation, as in IndicXlit: `score(w) = 0.55 × P_model(w) + 0.45 × P_freq(w)`.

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

30 messages per direction, in chat style. They were not used for training or for choosing the final model. The first two tables are run C, the final model.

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

Run C's answer to every message: [Roman → Hindi](results/chat/roman_to_hindi.md), [Hindi → Roman](results/chat/hindi_to_roman.md).

### How we fixed the shortened spellings: run E

Run E is an experiment that tests a fix for this problem. **The final model is still run C,** and all test scores above are run C's.

**The idea.** People drop letters in predictable ways, so we can make chat spellings from the sentences we already have. Only the Roman input changes. The Hindi answer stays exactly as written, so the model never learns a wrong answer.

**The preprocessing.** Every Roman → Hindi training sentence that can be shortened gets a second, shortened copy:

| Rule | Example |
|---|---|
| Very common words get their usual chat form | `hai`, `hain` → `h`, `nahi` → `nhi`, `bahut` → `bht`, `ke` → `k` |
| Drop an `a` that Hindi does not write | `kahte` → `khte`, `karta` → `krta` |
| Double vowels become single | `theek` → `thik`, `baat` → `bat` |
| Drop the final `n` of a nasal vowel, often | `kahan` → `kaha` |
| Sometimes drop every vowel inside the word | `steel` → `stl` |

For example, `is kriya ko praglan kahte hai` becomes `is kriya ko prgln khte h`, and the answer is still इस क्रिया को प्रगलन कहते हैं.

- **Not every word is shortened.** Each sentence gets its own share, from 30% to 90%, because real messages mix both styles.
- **Long words stay whole.** Apart from the common words, only words of 3 to 7 letters change.
- **Whole sentences only.** A lone `h` could be है or हैं, and only the other words can tell.
- **The normal sentences stay too,** so the model does not forget clean spelling.

This adds 9,982 rows to one pass (103,666 → 113,648). In them, `h` goes from 14 examples to about 4,100, and `nhi` from 2 to about 190.

**Training.** Run E continues from run C's best model for one pass, at half the learning rate (1e-4). The other settings are the same.

**The result.** Roman → Hindi:

| | Run C | Run E |
|---|---|---|
| Chat as typed, WER ↓ | 33.7 | **21.8** |
| Chat as typed, fully right ↑ | 3 of 30 | **7 of 30** |
| The 84 shortened words, right ↑ | 42 | **65** |
| Chat with clean spelling, WER ↓ | **9.4** | 9.9 |
| Validation sentences, shortened, WER ↓ | 28.1 | **20.6** |
| Validation sentences, normal, WER ↓ | 17.9 | **17.1** |

The two validation differences are clear (their 95% intervals do not include 0). No other validation score changed clearly, in either direction. Hindi → Roman chat stayed about the same (22 → 21 of 30 fully right).

**Very short messages.** We then tested both models on 20 new messages of 2 to 4 words, written by Claude after run E was trained:

| | Run C | Run E |
|---|---|---|
| Fully right ↑ | 6 of 20 | **10 of 20** |
| WER ↓ | 37.5 | **20.8** |
| Shortened words right ↑ | 17 of 34 | **25 of 34** |

| Typed | Right answer | Run C | Run E |
|---|---|---|---|
| `kya kr rhe ho` | क्या कर रहे हो | क्या क्र रहे हो | क्या कर रहे हो ✓ |
| `sb bdhiya` | सब बढ़िया | एसबी भदिया | सब बढ़िया ✓ |
| `pta nhi` | पता नहीं | पीटा नहीं | पता नहीं ✓ |
| `mt kr yr` | मत कर यार | एमटी के आरवाई | मत कर रेल |
| `kha ho` | कहाँ हो | खा हो | खा हो |

Run E fixed 4 messages and broke none. Each of its 10 misses has one wrong word. The same test had 30 longer messages with new slang, where run E also made fewer errors but still got most of the new words wrong.

**Read these numbers with care.**
- The shortened validation sentences use the same rules as run E's training, so 20.6 flatters it. The chat messages were written separately, so they are the fairer test.
- We built run E after seeing run C fail on the first 30 chat messages. The 20 very short ones are new, but both sets are small. New messages from real people are needed to confirm the gain.
- Run E was not scored on the test set.

**What it did not fix.**
- **English words:** `gym pakka` → जिम पैक, and `serious` came out in Russian letters. This needs English words written in Hindi letters in training, and a rule that allows only Hindi letters in Hindi answers.
- **Unclear short forms:** `kha h tu?` was read as खा (eat), not कहाँ (where).
- **Unseen words:** no change (23.9% → 23.2% right inside sentences), because run E adds spellings, not new words.

Run E's full output: [report](results/run-e/report.md). Its code is not in this repository, which covers the final model.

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

1. Test run E's chat spelling fix on messages collected from real people. If the gain holds, make it part of the final model.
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
- **It would not fix chat spellings alone.** `nhi` and `kl` still need examples in training, as in run E.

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
│   ├── run-e/                  Run E's report: the chat spelling experiment
│   └── pair_review/            The 200 hand-labelled pairs
│
├── EXPERIMENTS.md              Runs A to E, and every problem we hit
└── requirements.txt
```

## What is missing

- **Hindi only.** Telugu and other Dakshina languages are not trained.
- **The chat messages are few,** and not collected from real chats.

## What AI wrote

I used Claude (Claude Code) throughout. It wrote most of the code and the text in this repository. I proposed the 60 chat messages (edge cases) and their expected answers, and helped to read the results. I chose the direction at each step and the final model, ran the training and scoring on Kaggle, and reviewed and manually labelled the 200 generated pairs by hand for back-transliteration.

## Data and licences

Dakshina (Roark et al., 2020) is licensed under CC BY-SA 4.0, and its Hindi sentences come from Wikipedia. `data/hi/generated/pairs.tsv` is derived from it and has the same licence. The base model is under the Gemma Terms of Use.
