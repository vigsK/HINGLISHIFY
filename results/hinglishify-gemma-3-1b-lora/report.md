# Hinglishify-Gemma-3-1B-LoRA: validation, shortened spellings and chat messages

Printed by the Colab run on 31 December 2026.

## The first 30 chat messages

| Model | Typed, fully right | Typed, WER | Typed, shortened words right | Clean spelling, WER |
|---|---|---|---|---|
| LoRA | 8 of 30 | 16.8 | 71 of 84 | 10.4 |

## 50 messages with slang and very short ones

| Model | Typed, fully right | Typed, WER | Typed, shortened words right | Clean spelling, WER |
|---|---|---|---|---|
| LoRA | 19 of 50 | 19.8 | 113 of 135 | 13.2 |

These 80 messages were read while planning this model, so they flatter it.

## short, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | lora | 17.1 (13.8 to 20.5) | 9.3 (8.4 to 10.5) | 17.8 (16.6 to 19.5) |

## short, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | lora | 16.1 (13.0 to 19.3) | 9.3 (8.3 to 10.5) | 18.4 (17.0 to 20.1) |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | lora | 22.4 (18.6 to 26.0) |

## val, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (500) | lora-beam | 37.6 (33.2 to 41.8) | 21.5 (19.5 to 23.6) | - |
| r2n word (500) | lora-final | 45.8 (41.6 to 50.0) | 20.6 (18.3 to 22.8) | - |
| r2n word (500) | lora | 36.0 (31.8 to 40.2) | 22.6 (20.4 to 24.9) | - |
| n2r word (500) | lora-beam | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | lora-final | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | lora | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| r2n sent (508) | lora-beam | 19.9 (16.3 to 23.4) | 7.6 (7.0 to 8.3) | 15.3 (14.3 to 16.4) |
| r2n sent (508) | lora-final | 19.9 (16.3 to 23.4) | 7.6 (7.0 to 8.3) | 15.3 (14.3 to 16.4) |
| r2n sent (508) | lora | 19.9 (16.3 to 23.4) | 7.6 (7.0 to 8.3) | 15.3 (14.3 to 16.4) |
| n2r sent (508) | lora-beam | 7.1 (4.9 to 9.4) | 8.0 (7.6 to 8.5) | 28.0 (26.8 to 29.2) |
| n2r sent (508) | lora-final | 7.1 (4.9 to 9.4) | 8.0 (7.6 to 8.5) | 28.0 (26.8 to 29.2) |
| n2r sent (508) | lora | 7.1 (4.9 to 9.4) | 8.0 (7.6 to 8.5) | 28.0 (26.8 to 29.2) |
| r2n unseen word (393) | lora-beam | 32.6 (27.7 to 37.2) | 23.2 (20.8 to 25.7) | - |
| r2n unseen word (393) | lora-final | 40.7 (35.9 to 45.8) | 22.3 (19.9 to 25.1) | - |
| r2n unseen word (393) | lora | 31.0 (26.2 to 35.6) | 24.3 (21.8 to 26.6) | - |
| n2r unseen word (412) | lora-beam | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | lora-final | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | lora | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |

## val, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (500) | lora-beam | 37.6 (33.2 to 41.8) | 21.5 (19.5 to 23.6) | - |
| r2n word (500) | lora-final | 45.8 (41.6 to 50.0) | 20.6 (18.3 to 22.8) | - |
| r2n word (500) | lora | 36.0 (31.8 to 40.2) | 22.6 (20.4 to 24.9) | - |
| n2r word (500) | lora-beam | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | lora-final | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | lora | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| r2n sent (508) | lora-beam | 18.9 (15.4 to 22.0) | 7.6 (7.0 to 8.3) | 15.8 (14.8 to 17.0) |
| r2n sent (508) | lora-final | 18.9 (15.4 to 22.0) | 7.6 (7.0 to 8.3) | 15.8 (14.8 to 17.0) |
| r2n sent (508) | lora | 18.9 (15.4 to 22.0) | 7.6 (7.0 to 8.3) | 15.8 (14.8 to 17.0) |
| n2r sent (508) | lora-beam | 6.5 (4.3 to 8.7) | 8.0 (7.6 to 8.5) | 28.4 (27.2 to 29.6) |
| n2r sent (508) | lora-final | 6.5 (4.3 to 8.7) | 8.0 (7.6 to 8.5) | 28.4 (27.2 to 29.6) |
| n2r sent (508) | lora | 6.5 (4.3 to 8.7) | 8.0 (7.6 to 8.5) | 28.4 (27.2 to 29.6) |
| r2n unseen word (393) | lora-beam | 32.6 (27.7 to 37.2) | 23.2 (20.8 to 25.7) | - |
| r2n unseen word (393) | lora-final | 40.7 (35.9 to 45.8) | 22.3 (19.9 to 25.1) | - |
| r2n unseen word (393) | lora | 31.0 (26.2 to 35.6) | 24.3 (21.8 to 26.6) | - |
| n2r unseen word (412) | lora-beam | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | lora-final | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | lora | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | lora-beam | 24.4 (20.4 to 28.7) |
| r2n unseen words (595) inside sentences | lora-final | 24.4 (20.4 to 28.7) |
| r2n unseen words (595) inside sentences | lora | 24.4 (20.4 to 28.7) |
| n2r unseen words (573) inside sentences | lora-beam | 32.6 (28.8 to 36.6) |
| n2r unseen words (573) inside sentences | lora-final | 32.6 (28.8 to 36.6) |
| n2r unseen words (573) inside sentences | lora | 32.6 (28.8 to 36.6) |

