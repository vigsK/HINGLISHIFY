# HINGLISHIFY: experiment log

Seven training runs, A to G. **The final system is run G with its helpers.** Run C was the final model before it. Unless a line says otherwise, scores are on validation (500 words and 508 sentences per direction), with capitals and punctuation ignored. Test scores are in the [README](README.md#results). Full tables with 95% intervals: [runs A to D](results/validation/val-report.md), [run G beside C and F](results/run-g/val-report.md).

## Run G: 2.4 million rows, all layers

How it was made is in the [README](README.md#run-g-the-final-model). This is how we got there.

| Validation | C | F | G | C + helpers | F + helpers | **G + helpers** |
|---|---|---|---|---|---|---|
| Roman → Hindi words, exact ↑ | 48.8 | 45.8 | 54.2 | **65.6** | 63.2 | 63.2 |
| Hindi → Roman words, exact ↑ | 66.4 | 68.6 | **75.0** | **75.0** | 73.6 | **75.0** |
| Roman → Hindi sentences, WER ↓ | 17.9 | 15.3 | 9.2 | 9.3 | 9.5 | **8.7** |
| Hindi → Roman sentences, WER ↓ | 27.8 | 28.0 | **23.4** | 25.0 | 25.5 | 23.8 |

C, F and G without helpers use word counts for single Roman words.

- **Without helpers, run G is clearly better than C and F** in all four groups.
- **With helpers, the runs are much closer.** G is clearly better than F on sentences in both directions. On single words the difference is not clear.
- **Why G + helpers is final:** the fewest Roman → Hindi sentence errors, and 9 more points on single Roman words than without helpers. The price is 0.4 points on Hindi → Roman sentences. This was decided before run G was scored on test.
- **On chat messages the helpers hurt:** WER 10.4 without them, 14.4 with them (30 messages, scored after the choice).
- **Learning rate:** in a short test on 50,000 rows, 5e-5 was better than 1e-4 (mean CER 11.87 against 12.81). The full run used 1e-4. We did not train a full run with 5e-5, so it may be as good or better.
- **One difference from the code here:** the letter model's spellings in the training data came from a faster C++ version. On 60 random words, the Python version gives the same best spelling for 51.

## Runs A to D side by side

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

**Run E** is the fix for chat spellings. It continued from run C's best model for one pass (learning rate 1e-4), with a shortened copy of every Roman → Hindi sentence that can be shortened. On chat as typed, WER fell from 33.7 to 21.8. On normal sentences it fell from 17.9 to 17.1 (E minus C: -1.5 to -0.3), and nothing else on normal validation changed clearly. On the test set, scored later for comparison only, it was clearly better on Hindi → Roman words (65.9 vs 63.7) and clearly worse on Roman → Hindi words (48.2 vs 50.1), with no clear change on sentences ([report](results/run-e/test-report.md)). It was kept as an experiment. The rules and limits are [below](#runs-e-and-f-in-detail-chat-spellings), the scores in [results/run-e/report.md](results/run-e/report.md).

**Run F** trains from the original Gemma for 3 passes (5,787 steps, on a Colab L4), with run C's settings and rows, more short forms, a shortened copy of every Roman → Hindi sentence that can be shortened, and up to 5,000 everyday Wikipedia sentences per pass. The Roman side of those sentences uses spellings that people wrote in Dakshina. The best model was step 4,347, chosen on five groups including shortened sentences (mean CER 10.60, against 11.05 for E and 11.55 for C).
- **Better:** chat as typed (WER 16.8, E 21.8, C 33.7), shortened validation sentences (17.8, 20.6, 28.1) and normal Roman → Hindi sentences (validation 15.3, test 15.8 against C's 19.3).
- **Worse than C on test:** Roman → Hindi words (47.7 vs 50.1 exact) and Hindi → Roman sentences (WER 29.0 vs 27.8). More than half of the second gap comes from 5 of 5,000 answers that got stuck repeating a phrase.
- **Not separated:** more passes, everyday sentences and more short forms all changed at once, so we can't say which helped most.

[Executed notebook](notebooks/run_f_executed.ipynb). Reports: [validation and chat](results/run-f/report.md), [test](results/run-f/test-report.md). Run C was still the final model then.

## Final system

| Part | Version |
|---|---|
| Base model | `google/gemma-3-1b-it` |
| Model | run G, step 6,606, SHA-256 `57f608bdfe085ced44fddf71365aad55ff6fb28544abc559aba384e3840458f8` |
| Generation | Eager attention, no repeated marks, greedy. 4 answers for single Roman words |
| Helpers | `translit/combine.py`, weights 0.5, 0.65, 0.5 (Roman → Hindi) and 1.0, 0.65, 0.3 (Hindi → Roman) |

The final model before it, run C:

| Part | Version |
|---|---|
| Base model | `google/gemma-3-1b-it` |
| Adapter | run C, step 2,835, SHA-256 `9a1bcc22a83fb0e79ed8aeddb362e6665e97db5bb3f6c9f150dfb8a9d38910d9` |
| Generation | Eager attention, no repeated marks, greedy |
| Single Roman words | 4 answers, weight 0.55 for the model |

## Run C in detail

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

### Compared with runs A, B and D (validation)

| | Idea | Roman → Hindi words, exact | Mean CER of the four groups |
|---|---|---|---|
| A | Words once, sentences 4 times | 36.0 | 13.39 |
| B | Sentences vary, extra words, 4 passes | 33.4 | 13.70 |
| **C** | **New words from generated pairs** | **39.0** | **12.13** |
| **C + both fixes** | | **48.8** | **11.18** |
| D + both fixes | C plus words rescued from rejected pairs | 47.6 | 11.80 |

D was not clearly different from C, so C stayed.

## Runs E and F in detail: chat spellings

Two experiments to handle short chat messages such as `kl mil rhe h`. Run C was still the final model then.

- **Outcome:** WER on chat as typed fell from 33.7 to 21.8 with run E, and to **16.8 with run F** (30 messages).
- **Idea:** people drop letters in predictable ways, so we can make chat spellings from the sentences we have.
- **Run E:** one more pass from run C's best model, at half the learning rate. Every Roman → Hindi sentence that can be shortened gets a second, shortened copy.
- **Run F:** 3 passes from the original Gemma, with run C's settings. It has the shortened copies, more short forms, and up to 5,000 everyday Wikipedia sentences per pass, with Roman spellings that people wrote in Dakshina.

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
- Rows per pass: 103,666 (C) → 113,648 (E) → about 123,000 (F).

**Results, Roman → Hindi**

| | Run C | Run E | Run F |
|---|---|---|---|
| Chat as typed, WER ↓ | 33.7 | 21.8 | **16.8** |
| Chat as typed, fully right ↑ | 3 of 30 | 7 of 30 | **8 of 30** |
| The 84 shortened words, right ↑ | 42 | 65 | **71** |
| Chat with clean spelling, WER ↓ | **9.4** | 9.9 | 10.4 |
| 50 slang and very short messages, WER ↓ | 44.6 | 24.8 | **19.8** |
| Validation sentences, shortened, WER ↓ | 28.1 | 20.6 | **17.8** |
| Validation sentences, normal, WER ↓ | 17.9 | 17.1 | **15.3** |

- Run F's gains on both validation rows are clear against C and E (95% intervals do not include 0).
- Hindi → Roman chat stayed about the same (22, 21 and 20 of 30 fully right).

**Overall test scores:** the same test set as run C, scored after run C was chosen, for comparison only

| | Metric | Run C | Run E | Run F |
|---|---|---|---|---|
| Roman → Hindi words | Exact match ↑ | 50.1 | 48.2 ▼ | 47.7 ▼ |
| | CER ↓ | 18.2 | 19.0 ▼ | 19.3 ▼ |
| Hindi → Roman words | Exact match ↑ | 63.7 | **65.9** | 63.2 |
| | CER ↓ | 10.3 | **9.7** | 10.1 |
| Roman → Hindi sentences | WER ↓ | 19.3 | 18.5 | **15.8** |
| | CER ↓ | 10.8 | 10.4 | **7.9** |
| Hindi → Roman sentences | WER ↓ | 27.8 | 28.2 | 29.0 ▼ |
| | CER ↓ | 8.3 | 8.5 | 8.8 |

- **Bold:** clearly better than run C. **▼:** clearly worse. The rest is too close to call.
- **Run F is best for typing Hindi sentences in Roman,** in normal and short spelling. It costs a little on single words and Hindi → Roman.

| Typed | Right answer | Run C | Run E | Run F |
|---|---|---|---|---|
| `kch nhi` | कुछ नहीं | केच नहीं | कच नहीं | कुछ नहीं ✓ |
| `sb bdhiya` | सब बढ़िया | एसबी भदिया | सब बढ़िया ✓ | सब बढ़िया ✓ |
| `mt kr yr` | मत कर यार | एमटी के आरवाई | मत कर रेल | मत कर रेल |

**Read these numbers with care**
- The shortened validation sentences use our own rules, so they flatter runs E and F. Chat is the fairer test.
- Both chat sets are small, and we had read them before building run F.
- The test set has normal spelling, so it does not measure the chat fix.

**What is still wrong**
- **English words:** `ok done` → ठीक डोना, and `serious` came out in Russian letters.
- **Unclear short forms:** `kha h tu?` was read as खा (eat), not कहाँ (where).
- **Unseen words:** no real change (23.9% → 24.4% right inside sentences), because we added spellings, not new words.

Full output: [run E](results/run-e/report.md) ([test](results/run-e/test-report.md)), [run F](results/run-f/report.md) ([test](results/run-f/test-report.md)). The rules are in `translit/shorten.py`.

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
