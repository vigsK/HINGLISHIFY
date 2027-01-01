# HINGLISHIFY: the two models in detail

**[Hinglishify-Gemma-3-1B-Full](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-full)** ("Full") is the final model, used with its helpers. **[Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora)** ("LoRA") came before it. Five earlier runs led to these two. Their files are not in this repository, but the lessons they gave are below.

Unless a line says otherwise, scores are on validation (500 words and 508 sentences per direction), with capitals and punctuation ignored. Test scores are in the [README](README.md#results). Full table with 95% intervals: [validation report](results/hinglishify-gemma-3-1b-full/val-report.md).

## Hinglishify-Gemma-3-1B-Full

How it was made is in the [README](README.md#the-final-model-hinglishify-gemma-3-1b-full). This is how we got there.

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
