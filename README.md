# HINGLISHIFY

**Roman ↔ Hindi transliteration with Gemma 3 1B**

One small model, both directions:

```
kal mil rahe hain kya bro, 5 baje?   →   कल मिल रहे हैं क्या ब्रो, 5 बजे?
कल 5 बजे मिलते हैं                       →   kal 5 baje milte hain
```

- **Base model:** `google/gemma-3-1b-it`, fine-tuned with LoRA
- **Data:** the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina)
- **Final model:** run C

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

Blue: training data. Yellow: held-out data, never trained on. Purple: a step. Green: a result.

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

- All numbers are percentages.
- The original Gemma gets written instructions and no examples.
- Every gain is clear: the 95% intervals do not overlap ([test report](results/test/test-report.md)).

| Final model | Validation | Test |
|---|---|---|
| Roman → Hindi words, exact | 48.8 | 50.1 |
| Hindi → Roman words, exact | 66.4 | 63.7 |
| Roman → Hindi sentences, WER | 17.9 | 19.3 |
| Hindi → Roman sentences, WER | 27.8 | 27.8 |

- **Word counts help single Roman words only.** Exact match rises from 39.2 to 50.1, and CER falls from 22.0 to 18.2. The counts and Dakshina's words both come from Wikipedia, so expect less gain on real chat.
- **New words are the weak point.** Inside test sentences, 23.1% of unseen words are right from Roman and 36.0% from Hindi (original Gemma: 5.7% and 6.9%).

**How answers are scored**
- Any romanization that Dakshina lists for a word is correct, and CER uses the closest one. Sentences have one reference.
- Capitals and punctuation are ignored. If punctuation counts, sentence WER on test is 19.9 and 28.2.
- CER and WER are our own code, because a word can have several correct spellings. It was checked against `jiwer` on the 2,016 validation answers.
- Only the first non-empty line of an answer is scored, for every model.

The sections below use validation, where all choices were made. All runs and a dictionary baseline are in [the validation report](results/validation/val-report.md).

## Data preparation

**1. Clean the text** (`translit/normalize.py`, the same for training, inference and scoring)

| | Hindi | Roman |
|---|---|---|
| One standard Unicode form (NFC), single spaces, no invisible characters | yes | yes |
| Hindi digits become 0 to 9 (५ → 5) | yes | |
| Lower case | | yes |

Punctuation stays in the training text.

**2. Keep held-out text out**
- Words train on the train split. Sentences train on the dev split, minus 500 held out for validation.
- Only the separate dev and test files are read, because `rejoined.tsv` mixes the two.
- Dev sentences that are also in the test set are dropped.
- Training stops if a generated pair contains a dev or test word, or a validation or test sentence.

**3. Build the rows**
- Each sentence pair gives two rows, one per direction.
- A word with several answers keeps the most common one.
- A Roman word listed for 5 or more Hindi words is left out of Roman → Hindi: it has no clear answer.
- Sentences change on each pass: shorter pieces, or another listed spelling.
- New words come from [back-transliteration](#run-c-the-final-model).

**4. Make the prompt** (the loss counts only the answer)

```
User:  Roman to Hindi: kal milte hain
Model: कल मिलते हैं
```

## Run C, the final model

- **Problem:** two earlier runs were weak on unseen words. More practice on the same words only made run B memorise them.
- **Fix: back-transliteration.** Take real Hindi sentences with new words, and let run B write the Roman side.
- **Why it is safe:** the pairs train Roman → Hindi only, so the answer is always real Hindi, never machine output.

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

- **The filter** compares consonants, then vowels and nasals. A spelling that people used in Dakshina's training data always passes.
- **It is strict** because the first two versions let wrong spellings through. My reviews: [results/pair_review](results/pair_review).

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

- **Best model:** step 2,835, chosen by accuracy on validation. Loss picked the wrong model in run A.
- **Full log:** [the executed notebook](notebooks/run_c_executed.ipynb).

**Two fixes when it answers, without training**
1. **No repeated marks.** The model once wrote the same dot 424 times. It can no longer write the same vowel sign or dot twice in a row.
2. **Word counts for single Roman words.** The model gives 4 answers, and Hindi Wikipedia word counts help to choose: `ghumti` → घूमती, not घुमती.
   - Formula: `score(w) = 0.55 × P_model(w) + 0.45 × P_freq(w)`, with the weight chosen on 1,000 other dev words.
   - Name: n-best reranking with linear interpolation, as in IndicXlit.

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

Fix 1 is always on. Fix 2 is the single Roman word branch.

### Compared with the other runs (validation)

| | Idea | Roman → Hindi words, exact | Mean CER of the four groups |
|---|---|---|---|
| A | Words once, sentences 4 times | 36.0 | 13.39 |
| B | Sentences vary, extra words, 4 passes | 33.4 | 13.70 |
| **C** | **New words from generated pairs** | **39.0** | **12.13** |
| **C + both fixes** | | **48.8** | **11.18** |
| D + both fixes | C plus words rescued from rejected pairs | 47.6 | 11.80 |

D was not clearly different from C, so C stayed. Every run and problem: [EXPERIMENTS.md](EXPERIMENTS.md).

## Real chat text

Run C on 30 chat-style messages per direction, not used for training or for choosing the final model.

| Roman → Hindi | Fully right | WER | CER |
|---|---|---|---|
| As typed: `kl mil rhe h kya bro, 5 bje?` | 3 of 30 | 33.7 | 15.8 |
| Same messages, clean spelling: `kal mil rahe hain kya bro, 5 baje?` | 13 of 30 | 9.4 | 4.8 |

| Hindi → Roman | Fully right | WER |
|---|---|---|
| Any usual spelling counts (`mein`, `men`, `me`) | 22 of 30 | 5.7 |

- **Shortened words break it.** The same 84 words are 50% right as typed and 98% right when spelled out.
- **Why:** they are almost missing from training. One pass has `hai` 6,369 times but `h` 14 times.
- **English words are the second gap:** `assignment` → असेम्बलमेंट.
- **Every answer:** [Roman → Hindi](results/chat/roman_to_hindi.md), [Hindi → Roman](results/chat/hindi_to_roman.md).

### Run E: a short experiment for chat spellings

A one-pass experiment to handle short chat messages such as `kl mil rhe h`. **Run C is still the final model,** and the test scores at the top are run C's.

- **Outcome:** WER on chat as typed fell from 33.7 to 21.8 (30 messages), and scores on normal text stayed close to run C's.
- **Idea:** people drop letters in predictable ways, so we can make chat spellings from the sentences we have.
- **Data:** every Roman → Hindi training sentence that can be shortened gets a second, shortened copy. The Hindi answer does not change.
- **Training:** one more pass from run C's best model, at half the learning rate (1e-4). Other settings are the same.

| Rule | Example |
|---|---|
| Very common words get their usual chat form | `hai`, `hain` → `h`, `nahi` → `nhi`, `bahut` → `bht`, `ke` → `k` |
| Drop an `a` that Hindi does not write | `kahte` → `khte`, `karta` → `krta` |
| Double vowels become single | `theek` → `thik`, `baat` → `bat` |
| Drop the final `n` of a nasal vowel, often | `kahan` → `kaha` |
| Sometimes drop every vowel inside the word | `steel` → `stl` |

Example: `is kriya ko praglan kahte hai` → `is kriya ko prgln khte h`

- Each sentence shortens 30% to 90% of its words, because real messages mix both styles.
- Apart from the common words, only words of 3 to 7 letters change.
- Single words are not shortened: a lone `h` could be है or हैं.
- The normal sentences stay, so clean spelling is not forgotten.
- Rows per pass: 103,666 → 113,648. With the new rows, `h` goes from 14 examples to about 4,100.

**Results, Roman → Hindi**

| | Run C | Run E |
|---|---|---|
| Chat as typed, WER ↓ | 33.7 | **21.8** |
| Chat as typed, fully right ↑ | 3 of 30 | **7 of 30** |
| The 84 shortened words, right ↑ | 42 | **65** |
| Chat with clean spelling, WER ↓ | **9.4** | 9.9 |
| Validation sentences, shortened, WER ↓ | 28.1 | **20.6** |
| Validation sentences, normal, WER ↓ | 17.9 | **17.1** |

- Both validation gains are clear (95% intervals do not include 0). No other validation score changed clearly.
- Hindi → Roman chat stayed about the same (22 → 21 of 30 fully right).

**Overall test scores:** the same test set as run C, scored after run C was chosen, for comparison only

| | Metric | Run C (final) | Run E |
|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | **50.1** | 48.2 |
| | CER ↓ | **18.2** | 19.0 |
| Hindi → Roman words | Exact match ↑ | 63.7 | **65.9** |
| | CER ↓ | 10.3 | **9.7** |
| Roman → Hindi sentences | WER ↓ | 19.3 | 18.5 |
| | CER ↓ | 10.8 | 10.4 |
| Hindi → Roman sentences | WER ↓ | 27.8 | 28.2 |
| | CER ↓ | 8.3 | 8.5 |

- Bold marks a clear difference (its 95% interval does not include 0). The sentence scores are too close to call.
- On normal text, neither model is better overall. Run E's clear gain is on chat spellings.
- Full scores and intervals: [run E's test report](results/run-e/test-report.md).

**Very short messages:** 20 new ones of 2 to 4 words, written by Claude after run E was trained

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

- Run E fixed 4 messages and broke none. Each of its 10 misses has one wrong word.
- On 30 longer messages with new slang, run E made fewer errors but still got most new words wrong.

**Read these numbers with care**
- The shortened validation sentences use run E's own rules, so 20.6 flatters it. Chat is the fairer test.
- Run E was built after seeing run C fail on the first 30 messages, and both chat sets are small.
- The test set has normal spelling, so it does not measure the chat fix.

**What it did not fix**
- **English words:** `gym pakka` → जिम पैक, and `serious` came out in Russian letters.
- **Unclear short forms:** `kha h tu?` was read as खा (eat), not कहाँ (where).
- **Unseen words:** no change (23.9% → 23.2% right inside sentences), because run E adds spellings, not new words.

Run E's full output: [report](results/run-e/report.md). Its code is not in this repository, which covers the final model.

## Common errors

The final model's wrong single words in validation: 256 from Roman, 168 from Hindi.

| Error | Examples |
|---|---|
| **Unseen words** cause most errors: 223 of 256 (Roman → Hindi), 142 of 168 (Hindi → Roman) | `bhaunra` → भूरा, not भौंरा |
| **Vowel signs and nasals.** 109 of the 256 have every consonant right | `jitane` → जीतने, not जितने |
| **One character off:** 103 of 256 and 95 of 168 | दामों → `dampon`, not `damon` |
| **Hidden vowels in Roman.** 91 of the 168 differ only in vowels | व्यवस्थापक → `vyavsthapak`, not `vyavasthapak` |
| **A familiar word instead of the right one** | `netvest` → नेटवर्क्स, असंख्य → `adhik` |
| **Word counts prefer a common word** (14 broken, 63 fixed) | `chintu` → चिंता, not चिंटू |
| **Loops in long answers.** Fix 1 stops repeated marks, not repeated phrases | seen once, in run D |

Some "errors" are fair spellings that Dakshina does not list: `rifles` → राइफल्स, where it has only रायफल्स.

## Next steps

1. Test run E on messages from real people. If the gain holds, make it part of the final model.
2. Add English words and names in Hindi letters, and allow only Hindi letters in Hindi answers.
3. Train ByT5-Small, a byte-level model, on the same data (see below).
4. Stop repeated phrases during generation.

### Why a byte-level model could do better

Transliteration works letter by letter, but Gemma reads word pieces:

| Word | Gemma's pieces |
|---|---|
| घूमती | घ + ूम + ती |
| घुमती | घु + मती |
| `nahi` | nahi |
| `nhi` | n + hi |

- घूमती and घुमती differ by one vowel sign, yet share no piece. The model must learn each piece's spelling, which is hard for new words.
- This fits our main errors: unseen words and wrong vowel signs.
- [ByT5](https://arxiv.org/abs/2105.13626) reads raw bytes, so those two words differ only in that one sign.

ByT5's paper tested this on Dakshina (single words, Roman to native script, average of 12 languages, dev set):

| Model | Size | Input | CER ↓ |
|---|---|---|---|
| mT5-Small | 300M | Word pieces | 20.7 |
| ByT5-Small | about 300M | Bytes | **9.8** |

- **Not tested here,** and not comparable with our Hindi-only scores.
- **Smaller:** less than a third of the size of Gemma 3 1B.
- **Slower on long text:** a Hindi letter takes 3 bytes. The gain is also shown only for single words.
- **Chat spellings** would still need examples in training.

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
