# HINGLISHIFY: experiment log

Four training runs (A to D) led to the final model, **run C with two fixes**. Runs E and F came later, to test fixes for chat spellings. Unless a line says otherwise, scores are on validation (500 words and 508 sentences per direction), with capitals and punctuation ignored. The final model was scored on the test set once, after it was chosen: see the [README](README.md#results). The full tables with 95% intervals are in [results/validation/val-report.md](results/validation/val-report.md).

## All runs side by side

| | Run A | Run B | **Run C** | **Run C + fixes** | Run D + fixes |
|---|---|---|---|---|---|
| Roman → Hindi words, exact ↑ | 36.0 | 33.4 | 39.0 | **48.8** | 47.6 |
| Roman → Hindi words, CER ↓ | 23.7 | 25.1 | 21.5 | 18.7 | **18.4** |
| Roman → Hindi unseen words, exact ↑ | 29.0 | 28.5 | 32.8 | **43.3** | 42.2 |
| Hindi → Roman words, exact ↑ | **68.0** | 65.2 | 66.4 | 66.4 | 65.4 |
| Hindi → Roman words, CER ↓ | **8.6** | 10.6 | 8.7 | 8.7 | 9.7 |
| Roman → Hindi sentences, WER ↓ | 20.6 | 19.8 | 18.3 | **17.9** | 19.7 |
| Roman → Hindi sentences, CER ↓ | 12.0 | 11.4 | 10.2 | **9.3** | 11.1 |
| Hindi → Roman sentences, WER ↓ | 30.0 | 27.7 | 27.8 | 27.8 | **27.4** |
| Hindi → Roman sentences, CER ↓ | 9.2 | **7.7** | 8.1 | 8.1 | 7.9 |
| **Mean CER of the four groups** ↓ | 13.39 | 13.70 | 12.13 | **11.18** | 11.80 |

| Setting | Run A | Run B | **Run C** | Run D |
|---|---|---|---|---|
| Sentences per pass | 4 identical copies | 1 varied version | 2 varied versions | as C |
| Extra words | none | from training sentences | as B, plus generated pairs | as C, plus rescued words |
| Passes and steps | 2 (3,178) | 4 (5,368) | 2 (3,238) | 2 (3,484) |
| Dropout | 0.05 | 0.05 | 0.1 | 0.1 |
| Best model chosen by | loss (wrong, see below) | mean CER | mean CER | mean CER |

The same in every run: LoRA rank 32, alpha 64, learning rate 2e-4 with 3% warm-up and a cosine to zero, batch 64, weight decay 0.01, gradient clip 1.0, fp32, seed 13, one Kaggle T4.

## Run C: new words from generated pairs

**Why.** In runs A and B, about 80% of the unseen Hindi words inside Roman → Hindi sentences were wrong. Run B practised the known words more, memorised them, and did not improve on words.

**How the pairs were made and checked.** Run B's best model romanised 26,000 real Wikipedia sentences that contain an unseen word. The filter took three attempts:

| Filter | Pairs kept | My review of 100 random pairs |
|---|---|---|
| Same number of words, similar consonants | 16,812 | Too many wrong words, such as `jalisa` for मजलिस |
| Also vowels, h, y and nasals | 7,652 | 89 acceptable |
| Also inner vowels, and at most half a letter of difference per word | **6,262** | 93 acceptable |

My target was 95, so the last filter is just under it. It also throws away many good pairs, mostly English and short words. A spelling that a person used in Dakshina's training data is always allowed.

**Checks during training** (1,200 validation examples)

| Step | 405 | 810 | 1,215 | 1,620 | 2,025 | 2,430 | **2,835** | 3,238 |
|---|---|---|---|---|---|---|---|---|
| Mean CER | 21.15 | 15.70 | 13.75 | 12.59 | 12.32 | 11.79 | **11.23** | 11.28 |
| Validation loss | 1.317 | 1.051 | 0.929 | 0.856 | 0.827 | 0.800 | 0.791 | 0.789 |

**What we learned**
- **C is clearly better than A and B** on mean CER (95% intervals: -1.97 to -0.47 and -2.37 to -0.77), on Roman → Hindi word CER and on Roman → Hindi sentence WER. It is not clearly worse on anything.
- **The generated pairs are the likely reason,** because the gains are in the direction they cover. It is not proven: dropout, sentence versions and length changed too.
- **No overfitting:** validation loss fell at every check.
- **Unseen words are still the main weakness:** 23.5% right inside Roman → Hindi sentences (A 18.7%, B 19.3%).
- **The checks look better than the full score** (11.23 against 12.13), because they use fewer sentences and the best step was picked on them.

## The two fixes

| | Run C | Fix 1: no repeated marks | Fix 1 + best of 4, model only | Both fixes |
|---|---|---|---|---|
| Roman → Hindi words, exact | 39.0 | 39.0 | 41.2 | **48.8** |
| Roman → Hindi unseen words, exact | 32.8 | 32.8 | 35.1 | **43.3** |
| Roman → Hindi sentences, CER | 10.2 | 9.3 | 9.3 | **9.3** |
| Mean CER | 12.13 | 11.89 | 11.61 | **11.18** |

1. **No repeated marks.** Hindi never has the same vowel sign or dot twice in a row, so the model can't write it. This changed 4 of 2,016 answers. One of them had been the same dot 424 times.
2. **Word counts**, for single Roman words only: `score = 0.55 x model share + 0.45 x frequency share`, over the model's 4 best answers. Counts come from Dakshina's Wikipedia training text.
   - The weight was chosen on 1,000 dev words that share no word with validation: 40.2% right with the model alone, 47.8% at 0.55.
   - It fixed 63 words and broke 14, where a common word beat the right rare one (`hatna` हटना → हत्या).
   - The right answer is among the 4 for 65.4% of validation words, so that is the ceiling.
   - **This test flatters it:** all 500 correct answers are in the Wikipedia counts. Names and slang in real chat often are not.

## Runs A, B, D, E and F

**Run A** set the baseline: 2 passes over words and 4 copies of each sentence. By loss, the best model was step 1,500. By accuracy, the last one (step 3,178) was clearly better on Hindi → Roman words. From run B on, the best model is chosen by accuracy. Run A here means the last step.

**Run B** varied the sentences on every pass and gave words about half of the training signal. Hindi → Roman sentences improved. Words did not: training loss fell to 0.065 while word accuracy stood still, so the model had memorised the list.

**Run D** was run C plus 8,034 rows of single words rescued from rejected sentences. No measure changed clearly (mean CER, D minus C: -0.30 to +1.84). Most of the gap comes from one sentence where D repeated a phrase until the length limit. It was not worth the extra code, so its recipe is not in this repository. Its answers are in `results/validation`.

**Run E** is the fix for chat spellings. It continued from run C's best model for one pass (learning rate 1e-4), with a shortened copy of every Roman → Hindi sentence that can be shortened. On chat as typed, WER fell from 33.7 to 21.8. On normal sentences it fell from 17.9 to 17.1 (E minus C: -1.5 to -0.3), and nothing else on normal validation changed clearly. On the test set, scored later for comparison only, it was clearly better on Hindi → Roman words (65.9 vs 63.7) and clearly worse on Roman → Hindi words (48.2 vs 50.1), with no clear change on sentences ([report](results/run-e/test-report.md)). It is kept as an experiment: the final model is still run C. The rules and limits are in the [README](README.md#runs-e-and-f-chat-spellings), the scores in [results/run-e/report.md](results/run-e/report.md).

**Run F** trains from the original Gemma for 3 passes (5,787 steps, on a Colab L4), with run C's settings and rows, more short forms, a shortened copy of every Roman → Hindi sentence that can be shortened, and up to 5,000 everyday Wikipedia sentences per pass. The Roman side of those sentences uses spellings that people wrote in Dakshina. The best model was step 4,347, chosen on five groups including shortened sentences (mean CER 10.60, against 11.05 for E and 11.55 for C).
- **Better:** chat as typed (WER 16.8, E 21.8, C 33.7), shortened validation sentences (17.8, 20.6, 28.1) and normal Roman → Hindi sentences (validation 15.3, test 15.8 against C's 19.3).
- **Worse than C on test:** Roman → Hindi words (47.7 vs 50.1 exact) and Hindi → Roman sentences (WER 29.0 vs 27.8). More than half of the second gap comes from 5 of 5,000 answers that got stuck repeating a phrase.
- **Not separated:** more passes, everyday sentences and more short forms all changed at once, so we can't say which helped most.

[Executed notebook](notebooks/run_f_executed.ipynb). Reports: [validation and chat](results/run-f/report.md), [test](results/run-f/test-report.md). Run C is still the final model.

## Final model

| Part | Version |
|---|---|
| Base model | `google/gemma-3-1b-it` |
| Adapter | run C, step 2,835, SHA-256 `9a1bcc22a83fb0e79ed8aeddb362e6665e97db5bb3f6c9f150dfb8a9d38910d9` |
| Generation | Eager attention, no repeated marks, greedy |
| Single Roman words | 4 answers, weight 0.55 for the model |

## Problems we hit

| Problem | Cause | What we did |
|---|---|---|
| Answers right one at a time, but wrong in batches (32 of 64) | PyTorch's memory-efficient attention on the T4. The exact trigger is unknown | Generate with eager attention: 64 of 64. `evaluate.py` compares some answers with and without batches every time |
| Loss and accuracy disagreed on the best model | Loss is dominated by sentences | Choose by mean CER of the four groups |
| Out of GPU memory | Too many tokens at once (2,048) | Split each batch into pieces of 1,024 tokens |
| bf16 slower than fp32 (4.20 against 2.89 s per step) | Likely no native support on the T4 | Use fp32 |
| Reranking crashed at once, although tests passed | Gemma's tokenizer has one piece more than the model scores, and the test model had the wrong size | Handle both sizes, and give the test model Gemma's real size |
| One answer repeated the same dot 424 times | The model got stuck | Fix 1 |
| Run D repeated a whole phrase | The model got stuck in a longer loop | Open |
| Two copies of run A trained at once and uploaded to one folder | A queued Kaggle run started by itself | Score exact upload versions, one new folder per run |
