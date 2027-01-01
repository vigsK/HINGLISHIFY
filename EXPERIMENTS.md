# HINGLISHIFY: the two models in detail

**[Hinglishify-Gemma-3-1B-Full](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-full)** ("Full") is the final model, used with its helpers. **[Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora)** ("LoRA") came before it. Five earlier runs led to these two. Their files are not in this repository, but the lessons they gave are below.

Unless a line says otherwise, scores are on validation (500 words and 508 sentences per direction), with capitals and punctuation ignored. Test scores are in the [README](README.md#results). Full table with 95% intervals: [validation report](results/hinglishify-gemma-3-1b-full/val-report.md).

## Hinglishify-Gemma-3-1B-Full

How it was made: [data preparation](#data-preparation) and [training](#how-full-was-trained). This is how we got there.

### The two models on validation

| | Roman → Hindi words, exact ↑ | Hindi → Roman words, exact ↑ | Roman → Hindi sentences, WER ↓ | Hindi → Roman sentences, WER ↓ |
|---|---|---|---|---|
| LoRA, with word counts | 45.8 | 68.6 | 15.3 | 28.0 |
| LoRA + helpers | **63.2** | 73.6 | 9.5 | 25.5 |
| Full, with word counts | 54.2 | **75.0** | 9.2 | **23.4** |
| **Full + helpers (final)** | **63.2** | **75.0** | **8.7** | 23.8 |

- **Without helpers, Full is clearly better than LoRA** in all four groups.
- **With helpers, they are much closer.** Full is clearly better on sentences in both directions. On single words the difference is not clear.
- **Why Full + helpers is final:** the fewest Roman → Hindi sentence errors, and 9 more points on single Roman words than without helpers. The price is 0.4 points on Hindi → Roman sentences. This was decided before Full was scored on test.
- **On chat messages the helpers hurt:** WER 10.4 without them, 14.4 with them (30 messages, scored after the choice).
- **Learning rate:** in a short test on 50,000 rows each, 1e-4 was better than 5e-5 (mean CER 11.87 against 12.81), so the full run used 1e-4. We tried only these two values.
- **One difference from the code here:** the letter model's spellings in the training data came from a faster C++ version. On 60 random words, the Python version gives the same best spelling for 51.

| Part | Version |
|---|---|
| Base model | `google/gemma-3-1b-it` |
| Model | step 6,606, SHA-256 `57f608bdfe085ced44fddf71365aad55ff6fb28544abc559aba384e3840458f8` |
| Generation | Eager attention, no repeated marks, greedy. 4 answers for single Roman words |
| Helpers | `translit/combine.py`, weights 0.5, 0.65, 0.5 (Roman → Hindi) and 1.0, 0.65, 0.3 (Hindi → Roman) |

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
- **Do not compare these word scores with the other tables here or in the README.** They cover more dev words (2,320 Roman and 2,500 Hindi), and the helpers' weights for single Roman words were chosen again on 1,000 other dev words.
- **Run it again:** [optimisation_test.ipynb](notebooks/optimisation_test.ipynb), on a Colab L4. It needs access to our private checkpoint repo. The numbers above come from an earlier version of this notebook, with the same test.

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
- Most rows come from [back-transliteration](#how-full-was-trained).

**4. Make the prompt** (the loss counts only the answer)

```
User:  Roman to Hindi: kal milte hain
Model: कल मिलते हैं
```

## How Full was trained

- **Problem:** LoRA and the runs before it saw few different sentences. Inside sentences, about three quarters of the new Hindi words came out wrong.
- **Idea:** real Hindi sentences are easy to find, people's Roman spellings of them are not. So we use Dakshina's Wikipedia text and give every word a likely Roman spelling (back-transliteration, as in [Kirov et al., 2024](https://aclanthology.org/2024.cl-2.2/)).

**Where a word's Roman spelling comes from**
1. **Spellings that people wrote** in Dakshina's training data, drawn as often as people used them: about 95% of the words in simulated sentences.
2. **Otherwise, a mix of two models:** the [letter model](#the-helpers), and LoRA.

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

## More about the test scores

The scores are in the [README](README.md#results).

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

## More about real chat text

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

## Hinglishify-Gemma-3-1B-LoRA

- **Training:** LoRA on the original Gemma, 3 passes (5,787 steps, on a Colab L4). Best step: 4,347, chosen on five groups, one of them in chat spelling (mean CER 10.60).
- **Goal:** read short chat messages such as `kl mil rhe h`.
- **Executed notebook:** [hinglishify-gemma-3-1b-lora.ipynb](notebooks/hinglishify-gemma-3-1b-lora.ipynb). It calls this model run F, and compares it with two earlier runs, C and E.
- **Reports:** [validation and chat](results/hinglishify-gemma-3-1b-lora/report.md), [test](results/hinglishify-gemma-3-1b-lora/test-report.md).

**What one pass contains (about 123,000 rows)**

| Rows | Source |
|---|---|
| 66,337 single words | Dakshina train word lists, both directions |
| 10,681 more words | Taken from the training sentences |
| 17,756 sentences | Dakshina dev sentences, two versions each: shorter pieces and other listed spellings |
| 5,761 words and 3,131 sentences | Generated pairs, see below |
| Up to 5,000 sentences | Everyday Wikipedia sentences, with Roman spellings that people wrote in Dakshina |
| The rest | A shortened copy of every Roman → Hindi sentence that can be shortened |

**Settings**

| Setting | Value |
|---|---|
| LoRA | Rank 32, alpha 64, dropout 0.1 |
| Layers trained | Attention and feed-forward (2.5% of the weights). The rest of Gemma is frozen |
| Optimizer | AdamW, weight decay 0.01, gradients clipped at 1.0 |
| Learning rate | 2e-4, with 3% warm-up, then a cosine fall to zero |
| Batch size | 64 |
| Accuracy checks | Every quarter pass. Training stops after 4 checks in a row with no new best |
| Number format and seed | fp32, 13 |

### Generated pairs: new words

Real Hindi sentences with new words are easy to find. An earlier LoRA run wrote their Roman side, and a filter kept the pairs that sound right. They train Roman → Hindi only, so the answer is always real Hindi, never machine output.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart LR
    A["26,000 real Hindi sentences<br/>each with an unseen word"]:::data
    B["An earlier LoRA run writes<br/>the Roman side"]:::step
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

| Filter | Pairs kept | My review of 100 random pairs |
|---|---|---|
| Same number of words, similar consonants | 16,812 | Too many wrong words, such as `jalisa` for मजलिस |
| Also vowels, h, y and nasals | 7,652 | 89 acceptable |
| Also inner vowels, and at most half a letter of difference per word | **6,262** | 93 acceptable |

My target was 95, so the last filter is just under it. It also throws away many good pairs, mostly English and short words. A spelling that a person used in Dakshina's training data is always allowed.

My reviews: [results/pair_review](results/pair_review).

### Chat spellings

People drop letters in predictable ways, so we make chat spellings from the sentences we have (`translit/shorten.py`).

| Rule | Example |
|---|---|
| Very common words get their usual chat form | `hai`, `hain` → `h`, `nahi` → `nhi`, `bahut` → `bht`, `ke` → `k` |
| Drop an `a` that Hindi does not write | `kahte` → `khte`, `karta` → `krta` |
| Double vowels become single | `theek` → `thik`, `baat` → `bat` |
| Drop the final `n` of a nasal vowel, often | `kahan` → `kaha` |
| Sometimes drop every vowel inside the word | `steel` → `stl` |

- Each sentence shortens 30% to 90% of its words, because real messages mix both styles.
- Single words are not shortened: a lone `h` could be है or हैं.
- The normal sentences stay, so clean spelling is not forgotten.

**What is still wrong**
- **English words:** `ok done` → ठीक डोना, and `serious` came out in Russian letters.
- **Unclear short forms:** `kha h tu?` was read as खा (eat), not कहाँ (where).
- **Stuck answers:** on test, 5 of 5,000 Hindi → Roman answers repeated a phrase.
- **Not separated:** more passes, everyday sentences and more short forms came together, so we can't say which helped most.

### Word counts for single Roman words

The model gives 4 answers, and Hindi Wikipedia word counts help to choose: `ghumti` → घूमती, not घुमती.

- **Formula:** `score(w) = 0.55 × P_model(w) + 0.45 × P_freq(w)`. The weight was chosen with an earlier run, on 1,000 dev words that share no word with validation.
- **Name:** n-best reranking with linear interpolation, as in IndicXlit.
- **Validation flatters it:** all 500 correct answers are in the counts. Names and slang in real chat often are not.

## Post-training: DPO and RL

**DPO, tried once.** Full gave its top 4 answers for Dakshina's training words. Where a wrong answer came before the right one, or close behind it, the two made a pair. A small LoRA then learned to prefer the right one. On Roman → Hindi words it gave no clear gain over Full, so the final model does not use it. The test set was not used.

**What we would try next**

| | DPO | RL (such as GRPO) |
|---|---|---|
| Learns from | Pairs: right answer, and the model's own wrong one | Several answers per question, each with a reward |
| Signal | Which of the two is better | 1 − CER against the closest accepted answer, plus a bonus for an exact match |
| Where | Chat messages and whole sentences, not single words again | The same |
| Needs | Real chat messages with correct Hindi | The same, and more GPU time, because the model writes answers during training |
| Risk | Forgetting answers that were right | Finding a way to a high reward without better answers, so sentences and clean text must be checked too |

Single words leave little to gain this way: the helpers already correct many of them. Chat text is where the system is weakest.

## Why a byte-level model could do better

Transliteration works letter by letter, but Gemma reads word pieces:

| Word | Gemma's pieces |
|---|---|
| घूमती | घ + ूम + ती |
| घुमती | घु + मती |
| `nahi` | nahi |
| `nhi` | n + hi |

- घूमती and घुमती differ by one vowel sign, yet share no piece. The model must learn each piece's spelling, which is hard for new words.
- This fits our [main errors](README.md#common-errors-and-limitations): new words and wrong vowel signs. The letter model fixes part of it today.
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

## Problems we hit

| Problem | Cause | What we did |
|---|---|---|
| Answers right one at a time, but wrong in batches (32 of 64) | PyTorch's memory-efficient attention on the T4. The exact trigger is unknown | Generate with eager attention: 64 of 64. `evaluate.py` compares some answers with and without batches every time |
| Loss and accuracy disagreed on the best model | Loss is dominated by sentences | Choose by mean CER of the four groups |
| Out of GPU memory | Too many tokens at once (2,048) | Split each batch into pieces of 1,024 tokens |
| bf16 slower than fp32 (4.20 against 2.89 s per step) | Likely no native support on the T4 | Use fp32 |
| Reranking crashed at once, although tests passed | Gemma's tokenizer has one piece more than the model scores, and the test model had the wrong size | Handle both sizes, and give the test model Gemma's real size |
| One answer repeated the same dot 424 times | The model got stuck | The model can no longer write the same vowel sign or dot twice in a row |
| An earlier run repeated a whole phrase | The model got stuck in a longer loop | Open |
| Two copies of one run trained at once and uploaded to one folder | A queued Kaggle run started by itself | Score exact upload versions, one new folder per run |

## Train the models again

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

## Every file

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
├── EXPERIMENTS.md              Both models in detail, the helpers, smaller versions, and the problems we hit
└── requirements.txt
```
