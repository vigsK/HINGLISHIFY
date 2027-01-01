
## short, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | run-c-helpers | 25.4 (21.7 to 29.3) | 4.3 (4.0 to 4.7) | 11.5 (10.7 to 12.3) |
| r2n sent (508) | run-c | 9.3 (6.9 to 12.0) | 16.3 (14.2 to 19.8) | 28.1 (25.9 to 31.0) |
| r2n sent (508) | run-f-helpers | 27.6 (23.8 to 31.5) | 4.1 (3.8 to 4.6) | 10.7 (9.9 to 11.6) |
| r2n sent (508) | run-f | 17.1 (13.8 to 20.5) | 9.3 (8.4 to 10.5) | 17.8 (16.6 to 19.5) |
| r2n sent (508) | run-g-helpers | 30.5 (26.6 to 34.6) | 3.6 (3.2 to 3.9) | 9.5 (8.8 to 10.4) |
| r2n sent (508) | run-g | 29.7 (25.6 to 33.7) | 3.7 (3.3 to 4.2) | 9.8 (9.0 to 10.9) |

## short, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | run-c-helpers | 23.8 (20.3 to 27.8) | 4.4 (4.1 to 4.9) | 12.1 (11.3 to 12.9) |
| r2n sent (508) | run-c | 8.9 (6.5 to 11.4) | 16.2 (14.1 to 19.7) | 28.6 (26.4 to 31.6) |
| r2n sent (508) | run-f-helpers | 26.0 (22.4 to 29.9) | 4.3 (3.9 to 4.7) | 11.3 (10.5 to 12.2) |
| r2n sent (508) | run-f | 16.1 (13.0 to 19.3) | 9.3 (8.3 to 10.5) | 18.4 (17.0 to 20.1) |
| r2n sent (508) | run-g-helpers | 29.1 (25.2 to 33.5) | 3.7 (3.3 to 4.1) | 10.2 (9.4 to 11.1) |
| r2n sent (508) | run-g | 28.9 (24.8 to 32.7) | 3.8 (3.4 to 4.3) | 10.3 (9.5 to 11.4) |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | run-c-helpers | 40.5 (36.4 to 44.2) |
| r2n unseen words (595) inside sentences | run-c | 21.3 (17.9 to 24.9) |
| r2n unseen words (595) inside sentences | run-f-helpers | 39.7 (35.5 to 43.5) |
| r2n unseen words (595) inside sentences | run-f | 22.4 (18.6 to 26.0) |
| r2n unseen words (595) inside sentences | run-g-helpers | 43.9 (39.4 to 48.0) |
| r2n unseen words (595) inside sentences | run-g | 41.7 (36.9 to 45.8) |

## run-g minus run-f, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -9.3 to -7.0 |
| r2n sent | cer | -6.5 to -4.8 |

## run-g-helpers minus run-f-helpers, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -1.5 to -0.8 |
| r2n sent | cer | -0.8 to -0.4 |

## run-g-helpers minus run-g, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -0.8 to +0.1 |
| r2n sent | cer | -0.5 to +0.1 |
