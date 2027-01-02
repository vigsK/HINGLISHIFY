
## val, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (500) | lora-final | 45.8 (41.6 to 50.0) | 20.6 (18.3 to 22.8) | - |
| r2n word (500) | lora-helpers | 63.2 (59.0 to 67.4) | 11.2 (9.6 to 12.9) | - |
| r2n word (500) | lora | 36.0 (31.8 to 40.2) | 22.6 (20.4 to 24.9) | - |
| r2n word (500) | extended-beam | 49.8 (45.2 to 54.4) | 14.0 (12.3 to 15.6) | - |
| r2n word (500) | extended-final | 54.2 (49.6 to 58.4) | 13.2 (11.5 to 14.8) | - |
| r2n word (500) | extended-helpers | 63.2 (59.2 to 67.4) | 10.4 (8.8 to 11.8) | - |
| r2n word (500) | extended | 47.0 (42.4 to 51.4) | 15.0 (13.4 to 16.8) | - |
| n2r word (500) | lora-final | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | lora-helpers | 73.6 (69.6 to 77.4) | 6.4 (5.4 to 7.7) | - |
| n2r word (500) | lora | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | extended-beam | 75.0 (71.0 to 78.8) | 5.7 (4.7 to 6.8) | - |
| n2r word (500) | extended-final | 75.0 (71.0 to 78.8) | 5.7 (4.7 to 6.8) | - |
| n2r word (500) | extended-helpers | 75.0 (71.4 to 78.6) | 6.0 (5.0 to 7.2) | - |
| n2r word (500) | extended | 75.0 (71.0 to 78.8) | 5.7 (4.7 to 6.8) | - |
| r2n sent (508) | lora-final | 19.9 (16.3 to 23.4) | 7.6 (7.0 to 8.3) | 15.3 (14.3 to 16.4) |
| r2n sent (508) | lora-helpers | 33.1 (28.9 to 37.4) | 3.6 (3.2 to 3.9) | 9.5 (8.8 to 10.3) |
| r2n sent (508) | lora | 19.9 (16.3 to 23.4) | 7.6 (7.0 to 8.3) | 15.3 (14.3 to 16.4) |
| r2n sent (508) | extended-beam | 32.3 (28.1 to 36.2) | 3.3 (3.0 to 3.7) | 9.2 (8.4 to 10.0) |
| r2n sent (508) | extended-final | 32.3 (28.1 to 36.2) | 3.3 (3.0 to 3.7) | 9.2 (8.4 to 10.0) |
| r2n sent (508) | extended-helpers | 33.9 (29.7 to 38.4) | 3.1 (2.8 to 3.5) | 8.7 (7.9 to 9.4) |
| r2n sent (508) | extended | 32.3 (28.1 to 36.2) | 3.3 (3.0 to 3.7) | 9.2 (8.4 to 10.0) |
| n2r sent (508) | lora-final | 7.1 (4.9 to 9.4) | 8.0 (7.6 to 8.5) | 28.0 (26.8 to 29.2) |
| n2r sent (508) | lora-helpers | 9.1 (6.7 to 11.4) | 6.4 (6.1 to 6.8) | 25.5 (24.4 to 26.6) |
| n2r sent (508) | lora | 7.1 (4.9 to 9.4) | 8.0 (7.6 to 8.5) | 28.0 (26.8 to 29.2) |
| n2r sent (508) | extended-beam | 8.9 (6.5 to 11.4) | 5.9 (5.6 to 6.2) | 23.4 (22.5 to 24.6) |
| n2r sent (508) | extended-final | 8.9 (6.5 to 11.4) | 5.9 (5.6 to 6.2) | 23.4 (22.5 to 24.6) |
| n2r sent (508) | extended-helpers | 8.9 (6.5 to 11.2) | 6.0 (5.7 to 6.3) | 23.8 (22.8 to 24.9) |
| n2r sent (508) | extended | 8.9 (6.5 to 11.4) | 5.9 (5.6 to 6.2) | 23.4 (22.5 to 24.6) |
| r2n unseen word (393) | lora-final | 40.7 (35.9 to 45.8) | 22.3 (19.9 to 25.1) | - |
| r2n unseen word (393) | lora-helpers | 58.0 (53.4 to 62.6) | 12.8 (10.9 to 15.0) | - |
| r2n unseen word (393) | lora | 31.0 (26.2 to 35.6) | 24.3 (21.8 to 26.6) | - |
| r2n unseen word (393) | extended-beam | 39.9 (35.4 to 44.8) | 16.5 (14.7 to 18.4) | - |
| r2n unseen word (393) | extended-final | 45.8 (41.0 to 50.6) | 15.3 (13.4 to 17.3) | - |
| r2n unseen word (393) | extended-helpers | 56.7 (51.9 to 61.3) | 12.1 (10.4 to 14.1) | - |
| r2n unseen word (393) | extended | 36.6 (32.3 to 41.5) | 17.7 (15.8 to 19.7) | - |
| n2r unseen word (412) | lora-final | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | lora-helpers | 71.4 (66.7 to 76.0) | 7.2 (5.9 to 8.6) | - |
| n2r unseen word (412) | lora | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | extended-beam | 73.8 (69.4 to 78.4) | 6.2 (5.0 to 7.4) | - |
| n2r unseen word (412) | extended-final | 73.8 (69.4 to 78.4) | 6.2 (5.0 to 7.4) | - |
| n2r unseen word (412) | extended-helpers | 73.8 (69.4 to 78.2) | 6.7 (5.4 to 8.0) | - |
| n2r unseen word (412) | extended | 73.8 (69.4 to 78.4) | 6.2 (5.0 to 7.4) | - |

## val, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (500) | lora-final | 45.8 (41.6 to 50.0) | 20.6 (18.3 to 22.8) | - |
| r2n word (500) | lora-helpers | 63.2 (59.0 to 67.4) | 11.2 (9.6 to 12.9) | - |
| r2n word (500) | lora | 36.0 (31.8 to 40.2) | 22.6 (20.4 to 24.9) | - |
| r2n word (500) | extended-beam | 49.8 (45.2 to 54.4) | 14.0 (12.3 to 15.6) | - |
| r2n word (500) | extended-final | 54.2 (49.6 to 58.4) | 13.2 (11.5 to 14.8) | - |
| r2n word (500) | extended-helpers | 63.2 (59.2 to 67.4) | 10.4 (8.8 to 11.8) | - |
| r2n word (500) | extended | 47.0 (42.4 to 51.4) | 15.0 (13.4 to 16.8) | - |
| n2r word (500) | lora-final | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | lora-helpers | 73.6 (69.6 to 77.4) | 6.4 (5.4 to 7.7) | - |
| n2r word (500) | lora | 68.6 (64.4 to 72.6) | 8.3 (6.9 to 9.8) | - |
| n2r word (500) | extended-beam | 75.0 (71.0 to 78.8) | 5.7 (4.7 to 6.8) | - |
| n2r word (500) | extended-final | 75.0 (71.0 to 78.8) | 5.7 (4.7 to 6.8) | - |
| n2r word (500) | extended-helpers | 75.0 (71.4 to 78.6) | 6.0 (5.0 to 7.2) | - |
| n2r word (500) | extended | 75.0 (71.0 to 78.8) | 5.7 (4.7 to 6.8) | - |
| r2n sent (508) | lora-final | 18.9 (15.4 to 22.0) | 7.6 (7.0 to 8.3) | 15.8 (14.8 to 17.0) |
| r2n sent (508) | lora-helpers | 31.3 (27.4 to 35.4) | 3.7 (3.4 to 4.1) | 10.1 (9.3 to 11.0) |
| r2n sent (508) | lora | 18.9 (15.4 to 22.0) | 7.6 (7.0 to 8.3) | 15.8 (14.8 to 17.0) |
| r2n sent (508) | extended-beam | 31.5 (27.6 to 35.2) | 3.4 (3.1 to 3.8) | 9.6 (8.8 to 10.5) |
| r2n sent (508) | extended-final | 31.5 (27.6 to 35.2) | 3.4 (3.1 to 3.8) | 9.6 (8.8 to 10.5) |
| r2n sent (508) | extended-helpers | 32.3 (28.3 to 36.6) | 3.3 (2.9 to 3.6) | 9.3 (8.5 to 10.1) |
| r2n sent (508) | extended | 31.5 (27.6 to 35.2) | 3.4 (3.1 to 3.8) | 9.6 (8.8 to 10.5) |
| n2r sent (508) | lora-final | 6.5 (4.3 to 8.7) | 8.0 (7.6 to 8.5) | 28.4 (27.2 to 29.6) |
| n2r sent (508) | lora-helpers | 8.9 (6.5 to 11.2) | 6.4 (6.1 to 6.7) | 25.9 (24.8 to 27.0) |
| n2r sent (508) | lora | 6.5 (4.3 to 8.7) | 8.0 (7.6 to 8.5) | 28.4 (27.2 to 29.6) |
| n2r sent (508) | extended-beam | 8.7 (6.3 to 11.2) | 5.9 (5.6 to 6.2) | 23.9 (22.9 to 25.0) |
| n2r sent (508) | extended-final | 8.7 (6.3 to 11.2) | 5.9 (5.6 to 6.2) | 23.9 (22.9 to 25.0) |
| n2r sent (508) | extended-helpers | 8.7 (6.3 to 11.0) | 6.0 (5.7 to 6.3) | 24.2 (23.2 to 25.2) |
| n2r sent (508) | extended | 8.7 (6.3 to 11.2) | 5.9 (5.6 to 6.2) | 23.9 (22.9 to 25.0) |
| r2n unseen word (393) | lora-final | 40.7 (35.9 to 45.8) | 22.3 (19.9 to 25.1) | - |
| r2n unseen word (393) | lora-helpers | 58.0 (53.4 to 62.6) | 12.8 (10.9 to 15.0) | - |
| r2n unseen word (393) | lora | 31.0 (26.2 to 35.6) | 24.3 (21.8 to 26.6) | - |
| r2n unseen word (393) | extended-beam | 39.9 (35.4 to 44.8) | 16.5 (14.7 to 18.4) | - |
| r2n unseen word (393) | extended-final | 45.8 (41.0 to 50.6) | 15.3 (13.4 to 17.3) | - |
| r2n unseen word (393) | extended-helpers | 56.7 (51.9 to 61.3) | 12.1 (10.4 to 14.1) | - |
| r2n unseen word (393) | extended | 36.6 (32.3 to 41.5) | 17.7 (15.8 to 19.7) | - |
| n2r unseen word (412) | lora-final | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | lora-helpers | 71.4 (66.7 to 76.0) | 7.2 (5.9 to 8.6) | - |
| n2r unseen word (412) | lora | 67.7 (63.3 to 72.3) | 8.3 (6.8 to 9.8) | - |
| n2r unseen word (412) | extended-beam | 73.8 (69.4 to 78.4) | 6.2 (5.0 to 7.4) | - |
| n2r unseen word (412) | extended-final | 73.8 (69.4 to 78.4) | 6.2 (5.0 to 7.4) | - |
| n2r unseen word (412) | extended-helpers | 73.8 (69.4 to 78.2) | 6.7 (5.4 to 8.0) | - |
| n2r unseen word (412) | extended | 73.8 (69.4 to 78.4) | 6.2 (5.0 to 7.4) | - |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | lora-final | 24.4 (20.4 to 28.7) |
| r2n unseen words (595) inside sentences | lora-helpers | 41.0 (36.5 to 44.8) |
| r2n unseen words (595) inside sentences | lora | 24.4 (20.4 to 28.7) |
| r2n unseen words (595) inside sentences | extended-beam | 43.9 (39.1 to 48.1) |
| r2n unseen words (595) inside sentences | extended-final | 43.9 (39.1 to 48.1) |
| r2n unseen words (595) inside sentences | extended-helpers | 46.1 (41.7 to 50.1) |
| r2n unseen words (595) inside sentences | extended | 43.9 (39.1 to 48.1) |
| n2r unseen words (573) inside sentences | lora-final | 32.6 (28.8 to 36.6) |
| n2r unseen words (573) inside sentences | lora-helpers | 38.2 (34.3 to 42.3) |
| n2r unseen words (573) inside sentences | lora | 32.6 (28.8 to 36.6) |
| n2r unseen words (573) inside sentences | extended-beam | 44.5 (39.9 to 48.9) |
| n2r unseen words (573) inside sentences | extended-final | 44.5 (39.9 to 48.9) |
| n2r unseen words (573) inside sentences | extended-helpers | 42.4 (38.2 to 46.6) |
| n2r unseen words (573) inside sentences | extended | 44.5 (39.9 to 48.9) |

## extended-final minus lora-final, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n word | exact | +4.2 to +12.8 |
| r2n word | cer | -9.7 to -5.2 |
| n2r word | exact | +1.4 to +11.4 |
| n2r word | cer | -4.1 to -1.3 |
| r2n sent | wer | -7.0 to -5.4 |
| r2n sent | cer | -4.8 to -3.8 |
| n2r sent | wer | -5.4 to -3.8 |
| n2r sent | cer | -2.5 to -1.8 |
| r2n unseen word | exact | +0.0 to +10.4 |
| r2n unseen word | cer | -9.7 to -4.2 |
| n2r unseen word | exact | +1.0 to +11.2 |
| n2r unseen word | cer | -3.4 to -0.7 |

## extended-helpers minus lora-helpers, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n word | exact | -2.8 to +2.8 |
| r2n word | cer | -2.2 to +0.4 |
| n2r word | exact | -1.4 to +4.2 |
| n2r word | cer | -0.9 to +0.2 |
| r2n sent | wer | -1.2 to -0.5 |
| r2n sent | cer | -0.6 to -0.3 |
| n2r sent | wer | -2.3 to -1.1 |
| n2r sent | cer | -0.6 to -0.3 |
| r2n unseen word | exact | -4.6 to +2.3 |
| r2n unseen word | cer | -2.2 to +0.8 |
| n2r unseen word | exact | -0.7 to +5.6 |
| n2r unseen word | cer | -1.2 to +0.1 |

## extended-helpers minus extended-final, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n word | exact | +5.8 to +12.6 |
| r2n word | cer | -4.3 to -1.3 |
| n2r word | exact | -3.4 to +3.4 |
| n2r word | cer | -0.8 to +1.5 |
| r2n sent | wer | -0.9 to -0.1 |
| r2n sent | cer | -0.3 to +0.0 |
| n2r sent | wer | +0.1 to +0.6 |
| n2r sent | cer | -0.1 to +0.2 |
| r2n unseen word | exact | +6.6 to +14.8 |
| r2n unseen word | cer | -5.0 to -1.5 |
| n2r unseen word | exact | -4.1 to +4.1 |
| n2r unseen word | cer | -1.1 to +1.9 |
