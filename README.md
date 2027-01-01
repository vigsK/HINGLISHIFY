# HINGLISHIFY

**Roman ↔ Hindi transliteration with Gemma 3 1B**

One small model, both directions:

```
yr koi jugaad kr de, kl tk chahiye   →   यार कोई जुगाड़ कर दे, कल तक चाहिए
कल 5 बजे मिलते हैं                       →   kal 5 baje milte hain
```

- **Final model:** [Hinglishify-Gemma-3-1B-Full](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-full), all layers trained ("Full" below)
- **Smaller training run:** [Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora), LoRA only ("LoRA" below)
- **Try it:** [demo on Hugging Face](https://huggingface.co/spaces/kv590/hinglishify). Sign in to Hugging Face first: visitors who are not signed in get only a few answers a day
- **Base model:** `google/gemma-3-1b-it`
- **Data:** the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina)
- **Final system:** Full with its helpers (a small letter model and word counts)
- **Five earlier training runs** led to these two and are not in this repository. More on the two models: [EXPERIMENTS.md](EXPERIMENTS.md)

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

- **Every gain of the final system over LoRA is clear:** the 95% intervals of the differences do not include 0 ([test report](results/hinglishify-gemma-3-1b-full/test-report.md)).
- **LoRA here uses word counts** for single Roman words. Full alone has none. With the same counts it gets 53.4 on Roman → Hindi words.
- **The original Gemma** gets written instructions, without examples or with 5 from the training data ([report](results/original-gemma/test-report.md)). The examples help, except on Roman → Hindi sentences. The final system is far ahead of both.

| Final system | Validation | Test |
|---|---|---|
| Roman → Hindi words, exact | 63.2 | 65.8 |
| Hindi → Roman words, exact | 75.0 | 75.8 |
| Roman → Hindi sentences, WER | 8.7 | 8.9 |
| Hindi → Roman sentences, WER | 23.8 | 24.2 |

**What to know about these scores**
- **The final system was chosen on validation,** before Full was scored on the test set. The test set was used once for Full.
- **LoRA and two earlier runs had been scored on test before Full was designed,** so their test scores were known. No test data was used for training or for any setting.
- **The helpers are part of the gain.** They were never scored on test with LoRA. On validation, LoRA with the same helpers comes close: 9.5 against 8.7 WER (Roman → Hindi sentences), 25.5 against 23.8 (Hindi → Roman sentences), and there is no clear difference on single words (63.2 for both, and 73.6 against 75.0).
- **The helpers' word list is made from Wikipedia text** and knows almost all of the test's Hindi words, though not how people spelled them in Roman letters.
- **Words that are not in Dakshina's own training pairs:** inside Roman → Hindi test sentences, 45.4% are right (LoRA: 23.1%). Full may have seen some of them in Wikipedia sentences.

**How answers are scored**
- Any romanization that Dakshina lists for a word is correct, and CER uses the closest one. Sentences have one reference.
- Capitals and punctuation are ignored. If punctuation counts, the final sentence WER on test is 9.8 and 24.6.
- CER and WER are our own code, because a word can have several correct spellings. It was checked against `jiwer` on the 2,016 validation answers.
- Only the first non-empty line of an answer is scored, for every model.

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
- The preparation stops if a generated row contains a blocked dev or test word, or a validation or test sentence.

**3. Build the rows**
- Each sentence pair gives two rows, one per direction.
- A word with several answers keeps the most common one.
- A Roman word listed for 5 or more Hindi words is left out of Roman → Hindi: it has no clear answer.
- Sentences vary: shorter pieces, or another listed spelling.
- Most rows come from [back-transliteration](#the-final-model-hinglishify-gemma-3-1b-full).

**4. Make the prompt** (the loss counts only the answer)

```
User:  Roman to Hindi: kal milte hain
Model: कल मिलते हैं
```

## The final model: Hinglishify-Gemma-3-1B-Full

- **Problem:** LoRA and the runs before it saw few different sentences. Inside sentences, about three quarters of the new Hindi words came out wrong.
- **Idea:** real Hindi sentences are easy to find, people's Roman spellings of them are not. So we use Dakshina's Wikipedia text and give every word a likely Roman spelling (back-transliteration, as in [Kirov et al., 2024](https://aclanthology.org/2024.cl-2.2/)).

**Where a word's Roman spelling comes from**
1. **Spellings that people wrote** in Dakshina's training data, drawn as often as people used them: about 95% of the words in simulated sentences.
2. **Otherwise, a mix of two models:** the letter model below, and LoRA.

Each time a word is used, it can get another of its spellings, so the model sees both `nahi` and `nahin`.

**What the 2,399,748 rows contain**

| Rows | Share | Source |
|---|---|---|
| Simulated sentences | 68% | Wikipedia sentences, mostly Roman → Hindi. 30% of those are in chat spelling: `dekh` → `dkh` |
| Single words | 23% | Both directions |
| Real sentence pairs | 9% | Dakshina's dev sentences without the held-out ones, with more of them in the last fifth of training |

- Words from the dev and test lists are blocked, unless Dakshina's own training sentences contain them (521 of the 2,500 test words). Validation and test sentences are never used. Every file of rows was checked.

**Settings**

| Setting | LoRA | Full |
|---|---|---|
| Weights trained | LoRA, 26 million | All layers, 698 million. Only the word-piece table is frozen |
| Rows | About 123,000 per pass, 3 passes | 2.4 million, read once |
| Optimizer | AdamW, weight decay 0.01 | The same |
| Learning rate | 2e-4, cosine fall | 1e-4, 300 warm-up steps, then a straight line to zero |
| Batch | 64 rows | 16,384 tokens |
| Steps | 5,787 | 7,513 |
| Hardware | One Colab L4 | One A100, 3 h 24 min |

- **Best model:** step 6,606, chosen by mean CER in a quick check every 25 minutes: 10.66 → 8.03 → 7.92 → 7.38 → 7.12 → 6.78 → **6.64** → 6.65.
- **Data and method changed together,** so we cannot say which of the two helped more.
- **Full log:** [training-log.jsonl](results/hinglishify-gemma-3-1b-full/training-log.jsonl).

### The helpers

Gemma sometimes writes a word that does not fit the typed letters, or that does not exist. Two small helpers check it, without a GPU:

| | Knows | Does not know |
|---|---|---|
| **Gemma** (Full) | The whole sentence | Exactly which letters were typed |
| **Letter model** | Which Hindi letters can stand for the Roman ones | Any words |
| **Word counts** | Which Hindi words exist, and which often follow each other | What was typed |

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart LR
    Q["ghumti"]:::data
    G["Gemma's answers"]:::step
    L["Letter model's answers"]:::step
    C["Every possible word gets points<br/>from Gemma, letters and counts"]:::step
    Z["घूमती<br/>the most points"]:::out

    Q --> G --> C
    Q --> L --> C
    C --> Z

    classDef data fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef step fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    classDef held fill:#fef3c7,stroke:#d97706,color:#0f172a
    classDef out fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef drop fill:#f1f5f9,stroke:#94a3b8,color:#334155
```

- **The letter model** counts which letter pairs follow each other in Dakshina's training words (`k`-क, `m`-म). It is the "pair n-gram" baseline of the Dakshina paper.
- **For Hindi → Roman,** the counts are the spellings that people wrote for that word.
- **Points:** letters, Gemma and counts are multiplied by 0.5, 0.65 and 0.5 (Roman → Hindi) or 1.0, 0.65 and 0.3 (Hindi → Roman). We chose them on LoRA's validation answers, so validation scores with helpers may be slightly too good.
- **They help single words most:** on validation, 54.2 → 63.2 for Roman → Hindi. They make Hindi → Roman sentences slightly worse there (WER 23.4 → 23.8).
- **Code:** `translit/letters.py` and `translit/combine.py`.

**Gemma also cannot write the same vowel sign or dot twice in a row.** An earlier run once wrote the same dot 424 times.

### The two models on validation

| | Roman → Hindi words, exact ↑ | Hindi → Roman words, exact ↑ | Roman → Hindi sentences, WER ↓ | Hindi → Roman sentences, WER ↓ |
|---|---|---|---|---|
| LoRA, with word counts | 45.8 | 68.6 | 15.3 | 28.0 |
| LoRA + helpers | **63.2** | 73.6 | 9.5 | 25.5 |
| Full, with word counts | 54.2 | **75.0** | 9.2 | **23.4** |
| **Full + helpers (final)** | **63.2** | **75.0** | **8.7** | 23.8 |

Settings, LoRA's training data and the problems we hit: [EXPERIMENTS.md](EXPERIMENTS.md).

### Smaller versions of Full (quantisation)

The same Full model in four number formats, on dev data and one L4 GPU. Scores are with the helpers, in percent:

| | 32-bit (used for the test scores) | 16-bit | 8-bit | 4-bit |
|---|---|---|---|---|
| Size of the weights ↓ | 4.00 GB | 2.00 GB | 1.30 GB | **0.95 GB** |
| Most GPU memory ↓ | 5.04 GB | 2.52 GB | 1.98 GB | **1.51 GB** |
| One chat message, typical ↓ | **543 ms** | 633 ms | 1,968 ms | 748 ms |
| Sentences per second, in batches ↑ | **12.5** | 12.3 | 4.0 | 9.5 |
| Roman → Hindi words, exact ↑ | 66.7 | 66.7 | 66.6 | 66.5 |
| Hindi → Roman words, exact ↑ | 74.4 | 74.4 | 74.5 | 74.2 |
| Roman → Hindi sentences, WER ↓ | 8.7 | 8.7 | 8.7 | 8.7 |
| Hindi → Roman sentences, WER ↓ | 23.8 | 23.8 | 23.8 | 23.9 |
| Same answer as 32-bit, without helpers ↑ | - | 98.2 | 95.8 | 88.4 |

- **Smaller, but not faster.** The 8-bit and 4-bit versions use bitsandbytes, which saves memory but adds work to every step. Times are for the model alone, without the helpers.
- **Our rule, set before the run:** the 95% interval of every change must stay within 1 point, with and without the helpers. 16-bit and 8-bit pass. 4-bit just misses: without helpers, Hindi → Roman words fall from 73.3 to 72.2 (interval −1.9 to −0.3).
- **The final system stays in 32-bit:** it was the fastest here, and the test scores were measured with it.
- **Do not compare these word scores with the tables above.** They cover more dev words (2,320 Roman and 2,500 Hindi), and the helpers' weights for single Roman words were chosen again on 1,000 other dev words.
- **Run it again:** [optimisation_test.ipynb](notebooks/optimisation_test.ipynb), on a Colab L4. It needs access to our private checkpoint repo. The numbers above come from an earlier version of this notebook, with the same test.

## Real chat text

Chat-style messages, not used for training. We had read them while building both models, so they are not a blind test.

| Roman → Hindi, WER ↓ | LoRA | Full alone | Full + helpers (final) |
|---|---|---|---|
| 30 messages as typed: `kl mil rhe h kya bro, 5 bje?` | 16.8 | **10.4** | 14.4 |
| Fully right | 8 | **12** | 11 |
| The same messages, clean spelling | 10.4 | **5.4** | 6.9 |
| 50 slang and very short messages | 19.8 | **12.8** | 15.5 |
| Validation sentences, shortened by our rules | 17.8 | 9.8 | **9.5** |

**How does it do?** Better than LoRA, but far from solved. The final system gets 11 of 30 messages fully right as typed, and 20 of 30 with clean spelling. Hindi → Roman is easier: 26 of 30, with and without helpers (LoRA: 20).

**Why?** It knows the spellings it was trained on.
- **Dakshina itself** has almost none. In one pass of an earlier run, `hai` came 6,369 times but `h` 14 times.
- **Full** has about 456,000 rows in chat spelling, 19% of its training. Simple rules make them: `dekh` → `dkh`, `nahi` → `nhi`.
- **A short form outside those rules is usually wrong.** We checked all 219 shortened words in the 80 messages:

| Shortened words | Full alone, right | Full + helpers, right |
|---|---|---|
| Our rules can make them: `bht`, `nhi`, `krta` | 189 of 205 (92%) | 180 of 205 (88%) |
| Our rules cannot: `rs`, `msg`, `thnx` | 5 of 14 | 2 of 14 |

**Where does it break?** Answers of the final system:

| Problem | Example |
|---|---|
| Abbreviations | `500 rs` → 500 रूस (Russia), not रुपये. `feb` → फेब, not फरवरी |
| Short forms with two readings | `kha h tu?` → कहा है तू, not कहाँ |
| English words | `exam` → एकं, not एग्जाम. `late h` → लाते हैं, not लेट है |
| Slang and names that the helpers change | `mt kr yr` → मत कर या, not यार. `sarvam` → सर्वं |

- **The helpers hurt here.** The letter model does not know slang, so it can talk Gemma out of a right answer: Full alone writes मत कर यार.
- **That is why the demo also offers Full without helpers.** We did not change the final system for it: that choice was already made, and these sets are small.

**How would we close the gaps, and what would we need?**

| Gap | What we would do | What we would need |
|---|---|---|
| Abbreviations | Add them to the spelling rules and train again | A list of common ones with their full words, and a few GPU hours |
| English words and names | Add them to the training words | Pairs of English words and names with their usual Hindi spelling |
| The helpers | Trust them less on short, chat-like words | Chat messages kept only for tuning |
| Two readings | Train on more short messages, where only the other words can tell | Real conversations, not only Wikipedia sentences |
| A fair score | Test on messages that nobody saw while building | A few hundred real messages, shared with permission, without personal details, and checked by two Hindi readers |

**Every answer:** [final system](results/hinglishify-gemma-3-1b-full/chat/roman_to_hindi.md), [without helpers](results/hinglishify-gemma-3-1b-full/chat-without-helpers/roman_to_hindi.md), [slang](results/hinglishify-gemma-3-1b-full/slang/roman_to_hindi.md). Full's chat answers were made on a Mac in half precision.

## Common errors

The final system's wrong single words in validation: 184 of 500 from Roman, 125 of 500 from Hindi.

| Error | Examples |
|---|---|
| **New words** (not in Dakshina's own training pairs) cause most errors: 170 of 184 (Roman → Hindi), 108 of 125 (Hindi → Roman) | `vyakhakar` → व्याखाकर, not व्याख्याकार |
| **One character off:** 107 of 184 and 80 of 125 | गलतफहमी → `galatefahmi`, not `galatfahmi` |
| **Only vowel signs, nasals or vowels are wrong:** 106 of 184 and 80 of 125 | `sivana` → सिवना, not सिवाना |
| **A familiar word instead of the right one** | `din` → दिन, not दीन. `bagavati` → भगवती, not बगावती |
| **English words written by sound** | कंज्यूमर → `kanjumor`, not `consumer` |

**A common sentence it still gets wrong:** `kal milte hain` → काल मिलते हैं, not कल. Full makes this mistake itself, and the helpers do not correct it.

Some "errors" are fair: `orlando` → ऑरलैंडो, where Dakshina has only ओरलैंडो.

## Next steps

1. Close the chat gaps [listed above](#real-chat-text), starting with abbreviations, English words and names.
2. Trust the helpers less for short, chat-like words, tuned on messages from real people.
3. Choose the helpers' weights on data that is separate from validation.
4. Try ByT5-Small, a byte-level model, on the same data (see below).

### Why a byte-level model could do better

Transliteration works letter by letter, but Gemma reads word pieces:

| Word | Gemma's pieces |
|---|---|
| घूमती | घ + ूम + ती |
| घुमती | घु + मती |
| `nahi` | nahi |
| `nhi` | n + hi |

- घूमती and घुमती differ by one vowel sign, yet share no piece. The model must learn each piece's spelling, which is hard for new words.
- This fits our main errors: new words and wrong vowel signs. The letter model fixes part of it today.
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

The published model, with its helpers (about 2 GB, downloaded once):

```bash
pip install -r requirements.txt
python transliterate.py "yr koi jugaad kr de" "नमस्ते दोस्त"
```

Rescore the saved answers without a GPU. The first command downloads the Hindi part of Dakshina into `data/hi`. The archive is 2 GB, but only that part is stored:

```bash
mkdir -p data && curl -L https://storage.googleapis.com/gresearch/dakshina/dakshina_dataset_v1.0.tar | tar -xf - -C data --strip-components=1 dakshina_dataset_v1.0/hi
python evaluate.py report --out results/hinglishify-gemma-3-1b-full --compare full-helpers full-final      # validation
python chat.py report --out results/hinglishify-gemma-3-1b-full/chat
```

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

## Project structure

```
HINGLISHIFY/
├── prepare_g.py                1. Full's 2.4 million rows
├── train_g.py                  2. Full's training: all layers, with checks and checkpoints
├── evaluate.py                 3. Answers, scores with intervals, and the report
├── apply_helpers.py            4. Adds the helpers to saved answers
├── chat.py                     5. The chat message tests
├── transliterate.py            6. The final system on any text
├── make_pairs.py               LoRA's extra training pairs
├── train.py                    LoRA's training
│
├── translit/                   Code shared by the scripts above
│   ├── normalize.py            All text cleaning, for training, inference and scoring
│   ├── data.py                 Reads and splits Dakshina, and keeps held-out text out
│   ├── simulate.py             Full's simulated Roman spellings and its mix of rows
│   ├── letters.py              Helper: the letter model
│   ├── combine.py              Helpers, Gemma and word counts decide together
│   ├── sounds.py               Checks that a Roman word sounds like its Hindi word
│   ├── pairs.py                Chooses and filters LoRA's generated pairs
│   ├── recipes.py              LoRA's training rows
│   ├── shorten.py              Chat spellings, for both models
│   ├── everyday.py             LoRA's everyday sentences
│   ├── prompts.py              The prompt format
│   ├── generate.py             Loads the model and generates answers
│   ├── rerank.py               Chooses between answers with word counts (LoRA)
│   ├── metrics.py              Exact match, CER, WER and intervals
│   └── baselines.py            Prompts for the original Gemma, and the dictionary baseline
│
├── data/hi/generated/pairs.tsv LoRA's generated pairs (already made)
├── chat_messages/              30 chat messages per direction, and 50 with slang, with expected answers
├── notebooks/
│   ├── hinglishify-gemma-3-1b-lora.ipynb   LoRA's training, as it ran
│   └── optimisation_test.ipynb             Full in 16-bit, 8-bit and 4-bit: accuracy, size and speed
│
├── huggingface/
│   ├── model_card.md           The page of Hinglishify-Gemma-3-1B-Full
│   ├── model_card_lora.md      The page of Hinglishify-Gemma-3-1B-LoRA
│   ├── publish.py              Builds Full's page and the demo, checks them, and uploads
│   └── space/                  The demo app
│
├── results/
│   ├── hinglishify-gemma-3-1b-full/   Full: test, validation and chat reports, answers, training log
│   ├── hinglishify-gemma-3-1b-lora/   LoRA: test, validation and chat reports
│   ├── original-gemma/         Test scores of the original Gemma
│   └── pair_review/            The 200 hand-labelled pairs
│
├── EXPERIMENTS.md              Both models in detail, and the problems we hit
└── requirements.txt
```

## What is missing

- **Hindi only.** Telugu and other Dakshina languages are not trained.
- **The chat messages are few,** and not collected from real chats.

## What AI wrote

I used Claude (Claude Code) throughout. It wrote most of the code and the text in this repository. I proposed the 60 chat messages (edge cases) and their expected answers, and helped to read the results. I chose the direction at each step and the final model, ran the training and scoring on Kaggle and Colab (Claude started Full's training on a rented A100 after I approved it), and reviewed and manually labelled the 200 generated pairs by hand for back-transliteration.

## Data and licences

Dakshina (Roark et al., 2020) is licensed under CC BY-SA 4.0, and its Hindi sentences come from Wikipedia. `data/hi/generated/pairs.tsv` is derived from it and has the same licence. The base model is under the Gemma Terms of Use.
