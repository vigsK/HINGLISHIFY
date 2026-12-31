# Run F beside runs C and E: validation, shortened spellings and chat messages

Printed by the Colab run on 31 December 2026.

## The first 30 chat messages

| Model | Typed, fully right | Typed, WER | Typed, shortened words right | Clean spelling, WER |
|---|---|---|---|---|
| Run C | 3 of 30 | 33.7 | 42 of 84 | 9.4 |
| Run E | 7 of 30 | 21.8 | 65 of 84 | 9.9 |
| Run F | 8 of 30 | 16.8 | 71 of 84 | 10.4 |

## 50 messages with slang and very short ones

| Model | Typed, fully right | Typed, WER | Typed, shortened words right | Clean spelling, WER |
|---|---|---|---|---|
| Run C | 6 of 50 | 44.6 | 62 of 135 | 15.1 |
| Run E | 14 of 50 | 24.8 | 102 of 135 | 15.5 |
| Run F | 19 of 50 | 19.8 | 113 of 135 | 13.2 |

These 80 messages were read while planning run F, so they flatter it.

## short, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | run-c | 9.3 (6.9 to 12.0) | 16.3 (14.2 to 19.8) | 28.1 (25.9 to 31.0) |
| r2n sent (508) | run-e | 13.8 (10.6 to 16.7) | 11.3 (10.4 to 12.5) | 20.6 (19.4 to 22.0) |
| r2n sent (508) | run-f | 17.1 (13.8 to 20.5) | 9.3 (8.4 to 10.5) | 17.8 (16.6 to 19.5) |

## short, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | run-c | 8.9 (6.5 to 11.4) | 16.2 (14.1 to 19.7) | 28.6 (26.4 to 31.6) |
| r2n sent (508) | run-e | 13.0 (10.2 to 15.9) | 11.2 (10.3 to 12.4) | 20.9 (19.7 to 22.4) |
| r2n sent (508) | run-f | 16.1 (13.0 to 19.3) | 9.3 (8.3 to 10.5) | 18.4 (17.0 to 20.1) |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | run-c | 21.3 (17.9 to 24.9) |
| r2n unseen words (595) inside sentences | run-e | 21.2 (17.9 to 24.5) |
| r2n unseen words (595) inside sentences | run-f | 22.4 (18.6 to 26.0) |

## run-f minus run-c, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -12.9 to -8.1 |
| r2n sent | cer | -10.3 to -4.9 |

## run-f minus run-e, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -3.8 to -1.6 |
| r2n sent | cer | -3.1 to -1.1 |

## val, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (500) | run-c-beam | 41.2 (37.0 to 45.4) | 20.4 (18.4 to 22.6) | - |
| r2n word (500) | run-c-final | 48.8 (44.4 to 53.2) | 18.7 (16.6 to 20.9) | - |
| r2n word (500) | run-c | 39.0 (34.8 to 43.2) | 21.5 (19.4 to 23.7) | - |
| r2n word (500) | run-e-beam | 38.0 (34.0 to 42.0) | 21.1 (19.0 to 23.3) | - |
| r2n word (500) | run-e-final | 46.8 (42.6 to 51.0) | 18.0 (16.0 to 20.2) | - |
| r2n word (500) | run-e | 36.4 (32.4 to 40.6) | 21.7 (19.5 to 23.7) | - |
| r2n word (500) | run-f-beam | 37.6 (33.2 to 41.8) | 21.5 (19.5 to 23.6) | - |
| r2n word (500) | run-f-final | 45.8 (41.6 to 50.0) | 20.6 (18.3 to 22.8) | - |
| r2n word (500) | run-f | 36.0 (31.8 to 40.2) | 22.6 (20.4 to 24.9) | - |
| n2r word (500) | run-c-beam | 66.4 (62.0 to 70.4) | 8.7 (7.4 to 10.2) | - |
| n2r word (500) | run-c-final | 66.4 (62.0 to 70.4) | 8.7 (7.4 to 10.2) | - |
| n2r word (500) | run-c | 66.4 (62.0 to 70.4) | 8.7 (7.4 to 10.2) | - |
| n2r word (500) | run-e-beam | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-e-final | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-e | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-f-beam | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | run-f-final | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | run-f | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| r2n sent (508) | run-c-beam | 16.9 (13.8 to 20.1) | 9.3 (8.5 to 10.1) | 17.9 (16.9 to 19.1) |
| r2n sent (508) | run-c-final | 16.9 (13.8 to 20.1) | 9.3 (8.5 to 10.1) | 17.9 (16.9 to 19.1) |
| r2n sent (508) | run-c | 16.9 (13.8 to 20.1) | 9.3 (8.5 to 10.1) | 17.9 (16.9 to 19.1) |
| r2n sent (508) | run-e-beam | 18.1 (14.8 to 21.3) | 9.0 (8.2 to 9.9) | 17.1 (15.9 to 18.3) |
| r2n sent (508) | run-e-final | 18.1 (14.8 to 21.3) | 9.0 (8.2 to 9.9) | 17.1 (15.9 to 18.3) |
| r2n sent (508) | run-e | 18.1 (14.8 to 21.3) | 9.0 (8.2 to 9.9) | 17.1 (15.9 to 18.3) |
| r2n sent (508) | run-f-beam | 19.9 (16.3 to 23.4) | 7.6 (7.0 to 8.3) | 15.3 (14.3 to 16.4) |
| r2n sent (508) | run-f-final | 19.9 (16.3 to 23.4) | 7.6 (7.0 to 8.3) | 15.3 (14.3 to 16.4) |
| r2n sent (508) | run-f | 19.9 (16.3 to 23.4) | 7.6 (7.0 to 8.3) | 15.3 (14.3 to 16.4) |
| n2r sent (508) | run-c-beam | 7.9 (5.5 to 10.4) | 8.1 (7.7 to 8.5) | 27.8 (26.7 to 29.0) |
| n2r sent (508) | run-c-final | 7.9 (5.5 to 10.4) | 8.1 (7.7 to 8.5) | 27.8 (26.7 to 29.0) |
| n2r sent (508) | run-c | 7.9 (5.5 to 10.4) | 8.1 (7.7 to 8.5) | 27.8 (26.7 to 29.0) |
| n2r sent (508) | run-e-beam | 8.1 (5.9 to 10.4) | 8.1 (7.6 to 8.5) | 27.9 (26.8 to 29.1) |
| n2r sent (508) | run-e-final | 8.1 (5.9 to 10.4) | 8.1 (7.6 to 8.5) | 27.9 (26.8 to 29.1) |
| n2r sent (508) | run-e | 8.1 (5.9 to 10.4) | 8.1 (7.6 to 8.5) | 27.9 (26.8 to 29.1) |
| n2r sent (508) | run-f-beam | 7.1 (4.9 to 9.4) | 8.0 (7.6 to 8.5) | 28.0 (26.8 to 29.2) |
| n2r sent (508) | run-f-final | 7.1 (4.9 to 9.4) | 8.0 (7.6 to 8.5) | 28.0 (26.8 to 29.2) |
| n2r sent (508) | run-f | 7.1 (4.9 to 9.4) | 8.0 (7.6 to 8.5) | 28.0 (26.8 to 29.2) |
| r2n unseen word (393) | run-c-beam | 35.1 (30.8 to 39.7) | 22.5 (20.1 to 25.0) | - |
| r2n unseen word (393) | run-c-final | 43.3 (38.2 to 48.1) | 20.8 (18.3 to 23.4) | - |
| r2n unseen word (393) | run-c | 32.8 (28.5 to 37.4) | 23.7 (21.3 to 26.2) | - |
| r2n unseen word (393) | run-e-beam | 32.8 (28.5 to 37.4) | 23.2 (20.8 to 25.7) | - |
| r2n unseen word (393) | run-e-final | 41.5 (36.6 to 46.6) | 19.9 (17.6 to 22.4) | - |
| r2n unseen word (393) | run-e | 31.8 (27.5 to 36.4) | 23.3 (20.9 to 25.7) | - |
| r2n unseen word (393) | run-f-beam | 32.6 (27.7 to 37.2) | 23.2 (20.8 to 25.7) | - |
| r2n unseen word (393) | run-f-final | 40.7 (35.9 to 45.8) | 22.3 (19.9 to 25.1) | - |
| r2n unseen word (393) | run-f | 31.0 (26.2 to 35.6) | 24.3 (21.8 to 26.6) | - |
| n2r unseen word (412) | run-c-beam | 65.5 (61.2 to 70.4) | 8.7 (7.3 to 10.0) | - |
| n2r unseen word (412) | run-c-final | 65.5 (61.2 to 70.4) | 8.7 (7.3 to 10.0) | - |
| n2r unseen word (412) | run-c | 65.5 (61.2 to 70.4) | 8.7 (7.3 to 10.0) | - |
| n2r unseen word (412) | run-e-beam | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-e-final | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-e | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-f-beam | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | run-f-final | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | run-f | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |

## val, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (500) | run-c-beam | 41.2 (37.0 to 45.4) | 20.4 (18.4 to 22.6) | - |
| r2n word (500) | run-c-final | 48.8 (44.4 to 53.2) | 18.7 (16.6 to 20.9) | - |
| r2n word (500) | run-c | 39.0 (34.8 to 43.2) | 21.5 (19.4 to 23.7) | - |
| r2n word (500) | run-e-beam | 38.0 (34.0 to 42.0) | 21.1 (19.0 to 23.3) | - |
| r2n word (500) | run-e-final | 46.8 (42.6 to 51.0) | 18.0 (16.0 to 20.2) | - |
| r2n word (500) | run-e | 36.4 (32.4 to 40.6) | 21.7 (19.5 to 23.7) | - |
| r2n word (500) | run-f-beam | 37.6 (33.2 to 41.8) | 21.5 (19.5 to 23.6) | - |
| r2n word (500) | run-f-final | 45.8 (41.6 to 50.0) | 20.6 (18.3 to 22.8) | - |
| r2n word (500) | run-f | 36.0 (31.8 to 40.2) | 22.6 (20.4 to 24.9) | - |
| n2r word (500) | run-c-beam | 66.4 (62.0 to 70.4) | 8.7 (7.4 to 10.2) | - |
| n2r word (500) | run-c-final | 66.4 (62.0 to 70.4) | 8.7 (7.4 to 10.2) | - |
| n2r word (500) | run-c | 66.4 (62.0 to 70.4) | 8.7 (7.4 to 10.2) | - |
| n2r word (500) | run-e-beam | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-e-final | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-e | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-f-beam | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | run-f-final | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | run-f | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| r2n sent (508) | run-c-beam | 16.3 (13.2 to 19.5) | 9.2 (8.5 to 10.0) | 18.4 (17.3 to 19.6) |
| r2n sent (508) | run-c-final | 16.3 (13.2 to 19.5) | 9.2 (8.5 to 10.0) | 18.4 (17.3 to 19.6) |
| r2n sent (508) | run-c | 16.3 (13.2 to 19.5) | 9.2 (8.5 to 10.0) | 18.4 (17.3 to 19.6) |
| r2n sent (508) | run-e-beam | 17.3 (14.2 to 20.5) | 8.9 (8.2 to 9.9) | 17.5 (16.3 to 18.9) |
| r2n sent (508) | run-e-final | 17.3 (14.2 to 20.5) | 8.9 (8.2 to 9.9) | 17.5 (16.3 to 18.9) |
| r2n sent (508) | run-e | 17.3 (14.2 to 20.5) | 8.9 (8.2 to 9.9) | 17.5 (16.3 to 18.9) |
| r2n sent (508) | run-f-beam | 18.9 (15.4 to 22.0) | 7.6 (7.0 to 8.3) | 15.8 (14.8 to 17.0) |
| r2n sent (508) | run-f-final | 18.9 (15.4 to 22.0) | 7.6 (7.0 to 8.3) | 15.8 (14.8 to 17.0) |
| r2n sent (508) | run-f | 18.9 (15.4 to 22.0) | 7.6 (7.0 to 8.3) | 15.8 (14.8 to 17.0) |
| n2r sent (508) | run-c-beam | 7.7 (5.3 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.1 to 29.4) |
| n2r sent (508) | run-c-final | 7.7 (5.3 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.1 to 29.4) |
| n2r sent (508) | run-c | 7.7 (5.3 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.1 to 29.4) |
| n2r sent (508) | run-e-beam | 7.9 (5.7 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.0 to 29.4) |
| n2r sent (508) | run-e-final | 7.9 (5.7 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.0 to 29.4) |
| n2r sent (508) | run-e | 7.9 (5.7 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.0 to 29.4) |
| n2r sent (508) | run-f-beam | 6.5 (4.3 to 8.7) | 8.0 (7.6 to 8.5) | 28.4 (27.2 to 29.6) |
| n2r sent (508) | run-f-final | 6.5 (4.3 to 8.7) | 8.0 (7.6 to 8.5) | 28.4 (27.2 to 29.6) |
| n2r sent (508) | run-f | 6.5 (4.3 to 8.7) | 8.0 (7.6 to 8.5) | 28.4 (27.2 to 29.6) |
| r2n unseen word (393) | run-c-beam | 35.1 (30.8 to 39.7) | 22.5 (20.1 to 25.0) | - |
| r2n unseen word (393) | run-c-final | 43.3 (38.2 to 48.1) | 20.8 (18.3 to 23.4) | - |
| r2n unseen word (393) | run-c | 32.8 (28.5 to 37.4) | 23.7 (21.3 to 26.2) | - |
| r2n unseen word (393) | run-e-beam | 32.8 (28.5 to 37.4) | 23.2 (20.8 to 25.7) | - |
| r2n unseen word (393) | run-e-final | 41.5 (36.6 to 46.6) | 19.9 (17.6 to 22.4) | - |
| r2n unseen word (393) | run-e | 31.8 (27.5 to 36.4) | 23.3 (20.9 to 25.7) | - |
| r2n unseen word (393) | run-f-beam | 32.6 (27.7 to 37.2) | 23.2 (20.8 to 25.7) | - |
| r2n unseen word (393) | run-f-final | 40.7 (35.9 to 45.8) | 22.3 (19.9 to 25.1) | - |
| r2n unseen word (393) | run-f | 31.0 (26.2 to 35.6) | 24.3 (21.8 to 26.6) | - |
| n2r unseen word (412) | run-c-beam | 65.5 (61.2 to 70.4) | 8.7 (7.3 to 10.0) | - |
| n2r unseen word (412) | run-c-final | 65.5 (61.2 to 70.4) | 8.7 (7.3 to 10.0) | - |
| n2r unseen word (412) | run-c | 65.5 (61.2 to 70.4) | 8.7 (7.3 to 10.0) | - |
| n2r unseen word (412) | run-e-beam | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-e-final | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-e | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-f-beam | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | run-f-final | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | run-f | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | run-c-beam | 23.9 (20.3 to 27.6) |
| r2n unseen words (595) inside sentences | run-c-final | 23.9 (20.3 to 27.6) |
| r2n unseen words (595) inside sentences | run-c | 23.9 (20.3 to 27.6) |
| r2n unseen words (595) inside sentences | run-e-beam | 23.2 (19.7 to 26.7) |
| r2n unseen words (595) inside sentences | run-e-final | 23.2 (19.7 to 26.7) |
| r2n unseen words (595) inside sentences | run-e | 23.2 (19.7 to 26.7) |
| r2n unseen words (595) inside sentences | run-f-beam | 24.4 (20.4 to 28.7) |
| r2n unseen words (595) inside sentences | run-f-final | 24.4 (20.4 to 28.7) |
| r2n unseen words (595) inside sentences | run-f | 24.4 (20.4 to 28.7) |
| n2r unseen words (573) inside sentences | run-c-beam | 34.2 (30.5 to 38.2) |
| n2r unseen words (573) inside sentences | run-c-final | 34.2 (30.5 to 38.2) |
| n2r unseen words (573) inside sentences | run-c | 34.2 (30.5 to 38.2) |
| n2r unseen words (573) inside sentences | run-e-beam | 34.4 (30.8 to 38.3) |
| n2r unseen words (573) inside sentences | run-e-final | 34.4 (30.8 to 38.3) |
| n2r unseen words (573) inside sentences | run-e | 34.4 (30.8 to 38.3) |
| n2r unseen words (573) inside sentences | run-f-beam | 32.6 (28.8 to 36.6) |
| n2r unseen words (573) inside sentences | run-f-final | 32.6 (28.8 to 36.6) |
| n2r unseen words (573) inside sentences | run-f | 32.6 (28.8 to 36.6) |

## run-f-final minus run-c-final, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n word | exact | -6.4 to +0.4 |
| r2n word | cer | -0.1 to +4.0 |
| n2r word | exact | -1.8 to +5.8 |
| n2r word | cer | -1.7 to +0.8 |
| r2n sent | wer | -3.3 to -1.9 |
| r2n sent | cer | -2.1 to -1.1 |
| n2r sent | wer | -0.6 to +1.0 |
| n2r sent | cer | -0.5 to +0.4 |
| r2n unseen word | exact | -6.4 to +1.8 |
| r2n unseen word | cer | -1.0 to +3.8 |
| n2r unseen word | exact | -1.9 to +6.3 |
| n2r unseen word | cer | -1.6 to +0.8 |

## run-f-final minus run-e-final, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n word | exact | -4.2 to +2.2 |
| r2n word | cer | +0.5 to +4.7 |
| n2r word | exact | -2.8 to +4.2 |
| n2r word | cer | -1.4 to +1.2 |
| r2n sent | wer | -2.5 to -1.0 |
| r2n sent | cer | -2.0 to -0.8 |
| n2r sent | wer | -0.7 to +1.0 |
| n2r sent | cer | -0.5 to +0.5 |
| r2n unseen word | exact | -4.3 to +2.8 |
| r2n unseen word | cer | +0.0 to +4.9 |
| n2r unseen word | exact | -2.7 to +5.3 |
| n2r unseen word | cer | -1.6 to +1.0 |
