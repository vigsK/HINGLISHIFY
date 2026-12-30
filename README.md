# Roman ↔ Hindi transliteration with Gemma 3 1B

One small model that writes Hindi in Roman letters and Roman letters in Hindi:

```
kal mil rahe hain kya bro, 5 baje?   →   कल मिल रहे हैं क्या ब्रो, 5 बजे?
कल 5 बजे मिलते हैं                       →   kal 5 baje milte hain
```

It is `google/gemma-3-1b-it`, fine-tuned with LoRA on the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina). The final model is **run C**.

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

## Run C, the final model

**The problem it solves.** Two earlier runs were weak on Hindi words they had never seen. More practice on the same words did not help: run B memorised them. The model needed new words.

**The idea: back-transliteration.** Take real Hindi sentences with new words from Dakshina's Wikipedia training text, and let our own model (run B) write the Roman side. Use those pairs for Roman → Hindi only, so the answer the model learns is always real Hindi, never machine output.

| Step | Sentences left |
|---|---|
| Clean Hindi sentences that contain an unseen word, romanised by run B | 26,000 |
| Every word must sound like its Hindi word (consonants, then vowels and nasals) | 6,262 |
| My review of 100 random pairs | 93 acceptable, 7 not |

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
3. Try a character-level model such as ByT5 as a comparison: Gemma's word pieces hide the letters inside a word.
4. Stop repeated phrases during generation.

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

| File | What it does |
|---|---|
| `get_data.py` | Downloads the Hindi part of Dakshina |
| `make_pairs.py` | Makes run C's extra pairs (the result is already in `data/hi/generated`) |
| `train.py` | LoRA training with checkpoints, resume and early stopping |
| `evaluate.py` | Answers, scores with intervals, and the report |
| `chat.py` | The chat message tests |
| `transliterate.py` | The final model on any text |
| `translit/normalize.py` | All text cleaning, shared by training, inference and scoring |
| `translit/data.py` | Reads and splits Dakshina, and keeps held-out text out |
| `translit/recipes.py` | The training rows of runs A, B and C |
| `translit/pairs.py`, `sounds.py` | Choosing and filtering the generated pairs |
| `translit/generate.py`, `rerank.py` | Generation, and choosing between answers with word counts |

**How leaks are prevented.** Words train on the train split. Sentences train on the dev split, with 500 distinct sentences held out for validation. Dev sentences that also appear in the test set are dropped. No generated pair contains a word from the dev or test lists, or a validation or test sentence. Training stops if a generated pair breaks this.

## What is missing

- **Hindi only.** Telugu and other Dakshina languages are not trained.
- **The chat messages are few,** and not collected from real chats.

## What AI wrote

I used Claude (Claude Code) throughout. It wrote most of the code and the text in this repository. I proposed the 60 chat messages (edge cases) and their expected answers, and helped to read the results. I chose the direction at each step and the final model, ran the training and scoring on Kaggle, and reviewed and manually labelled the 200 generated pairs by hand for back-transliteration.

## Data and licences

Dakshina (Roark et al., 2020) is licensed under CC BY-SA 4.0, and its Hindi sentences come from Wikipedia. `data/hi/generated/pairs.tsv` is derived from it and has the same licence. The base model is under the Gemma Terms of Use.
