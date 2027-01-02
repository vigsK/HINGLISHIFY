
## short, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | lora-helpers | 27.6 (23.8 to 31.5) | 4.1 (3.8 to 4.6) | 10.7 (9.9 to 11.6) |
| r2n sent (508) | lora | 17.1 (13.8 to 20.5) | 9.3 (8.4 to 10.5) | 17.8 (16.6 to 19.5) |
| r2n sent (508) | extended-helpers | 30.5 (26.6 to 34.6) | 3.6 (3.2 to 3.9) | 9.5 (8.8 to 10.4) |
| r2n sent (508) | extended | 29.7 (25.6 to 33.7) | 3.7 (3.3 to 4.2) | 9.8 (9.0 to 10.9) |

## short, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | lora-helpers | 26.0 (22.4 to 29.9) | 4.3 (3.9 to 4.7) | 11.3 (10.5 to 12.2) |
| r2n sent (508) | lora | 16.1 (13.0 to 19.3) | 9.3 (8.3 to 10.5) | 18.4 (17.0 to 20.1) |
| r2n sent (508) | extended-helpers | 29.1 (25.2 to 33.5) | 3.7 (3.3 to 4.1) | 10.2 (9.4 to 11.1) |
| r2n sent (508) | extended | 28.9 (24.8 to 32.7) | 3.8 (3.4 to 4.3) | 10.3 (9.5 to 11.4) |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | lora-helpers | 39.7 (35.5 to 43.5) |
| r2n unseen words (595) inside sentences | lora | 22.4 (18.6 to 26.0) |
| r2n unseen words (595) inside sentences | extended-helpers | 43.9 (39.4 to 48.0) |
| r2n unseen words (595) inside sentences | extended | 41.7 (36.9 to 45.8) |

## extended minus lora, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -9.3 to -7.0 |
| r2n sent | cer | -6.5 to -4.8 |

## extended-helpers minus lora-helpers, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -1.5 to -0.8 |
| r2n sent | cer | -0.8 to -0.4 |

## extended-helpers minus extended, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -0.8 to +0.1 |
| r2n sent | cer | -0.5 to +0.1 |
