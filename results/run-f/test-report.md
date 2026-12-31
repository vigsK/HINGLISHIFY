# Run F on the test set, beside runs C and E

Scored on 31 December 2026, after run C was chosen as the final model.

## test, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (4442) | run-c-final | 50.1 (48.5 to 51.5) | 18.2 (17.4 to 18.9) | - |
| r2n word (4442) | run-e-final | 48.2 (46.8 to 49.8) | 19.0 (18.3 to 19.7) | - |
| r2n word (4442) | run-f-beam | 38.1 (36.7 to 39.6) | 21.3 (20.6 to 22.1) | - |
| r2n word (4442) | run-f-final | 47.7 (46.1 to 49.3) | 19.3 (18.5 to 20.1) | - |
| r2n word (4442) | run-f | 36.3 (34.9 to 37.8) | 22.6 (21.9 to 23.4) | - |
| n2r word (2500) | run-c-final | 63.7 (61.8 to 65.6) | 10.3 (9.6 to 11.1) | - |
| n2r word (2500) | run-e-final | 65.9 (64.1 to 67.8) | 9.7 (9.0 to 10.4) | - |
| n2r word (2500) | run-f-beam | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| n2r word (2500) | run-f-final | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| n2r word (2500) | run-f | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| r2n sent (5000) | run-c-final | 14.1 (13.2 to 15.1) | 10.8 (10.1 to 11.8) | 19.3 (18.7 to 20.2) |
| r2n sent (5000) | run-e-final | 15.5 (14.5 to 16.5) | 10.4 (9.5 to 11.6) | 18.5 (17.7 to 19.7) |
| r2n sent (5000) | run-f-beam | 17.9 (16.9 to 19.0) | 7.9 (7.7 to 8.3) | 15.8 (15.4 to 16.2) |
| r2n sent (5000) | run-f-final | 17.9 (16.9 to 19.0) | 7.9 (7.7 to 8.3) | 15.8 (15.4 to 16.2) |
| r2n sent (5000) | run-f | 17.9 (16.9 to 19.0) | 7.9 (7.7 to 8.3) | 15.8 (15.4 to 16.2) |
| n2r sent (5000) | run-c-final | 7.1 (6.4 to 7.9) | 8.3 (8.0 to 8.7) | 27.8 (27.4 to 28.3) |
| n2r sent (5000) | run-e-final | 7.4 (6.7 to 8.1) | 8.5 (8.1 to 9.2) | 28.2 (27.7 to 28.9) |
| n2r sent (5000) | run-f-beam | 6.8 (6.1 to 7.6) | 8.8 (8.3 to 9.6) | 29.0 (28.2 to 30.2) |
| n2r sent (5000) | run-f-final | 6.8 (6.1 to 7.6) | 8.8 (8.3 to 9.6) | 29.0 (28.2 to 30.2) |
| n2r sent (5000) | run-f | 6.8 (6.1 to 7.6) | 8.8 (8.3 to 9.6) | 29.0 (28.2 to 30.2) |
| r2n unseen word (3526) | run-c-final | 45.8 (44.2 to 47.4) | 19.9 (19.0 to 20.7) | - |
| r2n unseen word (3526) | run-e-final | 44.0 (42.4 to 45.7) | 20.7 (19.8 to 21.4) | - |
| r2n unseen word (3526) | run-f-beam | 33.7 (32.2 to 35.2) | 23.0 (22.2 to 23.7) | - |
| r2n unseen word (3526) | run-f-final | 43.0 (41.4 to 44.6) | 21.2 (20.4 to 22.0) | - |
| r2n unseen word (3526) | run-f | 31.8 (30.5 to 33.3) | 24.4 (23.7 to 25.2) | - |
| n2r unseen word (1979) | run-c-final | 62.0 (59.9 to 64.1) | 10.5 (9.7 to 11.2) | - |
| n2r unseen word (1979) | run-e-final | 64.1 (62.0 to 66.2) | 9.9 (9.1 to 10.6) | - |
| n2r unseen word (1979) | run-f-beam | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |
| n2r unseen word (1979) | run-f-final | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |
| n2r unseen word (1979) | run-f | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |

## test, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (4442) | run-c-final | 50.0 (48.5 to 51.5) | 18.2 (17.4 to 18.9) | - |
| r2n word (4442) | run-e-final | 48.2 (46.8 to 49.8) | 19.0 (18.3 to 19.7) | - |
| r2n word (4442) | run-f-beam | 38.1 (36.7 to 39.6) | 21.3 (20.6 to 22.1) | - |
| r2n word (4442) | run-f-final | 47.7 (46.1 to 49.3) | 19.3 (18.5 to 20.1) | - |
| r2n word (4442) | run-f | 36.3 (34.9 to 37.8) | 22.6 (21.9 to 23.4) | - |
| n2r word (2500) | run-c-final | 63.7 (61.8 to 65.6) | 10.3 (9.6 to 11.1) | - |
| n2r word (2500) | run-e-final | 65.9 (64.1 to 67.8) | 9.7 (9.0 to 10.4) | - |
| n2r word (2500) | run-f-beam | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| n2r word (2500) | run-f-final | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| n2r word (2500) | run-f | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| r2n sent (5000) | run-c-final | 13.5 (12.6 to 14.4) | 10.7 (10.0 to 11.7) | 19.9 (19.3 to 20.8) |
| r2n sent (5000) | run-e-final | 14.6 (13.7 to 15.6) | 10.4 (9.4 to 11.6) | 19.1 (18.3 to 20.2) |
| r2n sent (5000) | run-f-beam | 16.9 (15.9 to 18.0) | 8.1 (7.7 to 8.7) | 16.4 (16.0 to 16.9) |
| r2n sent (5000) | run-f-final | 16.9 (15.9 to 18.0) | 8.1 (7.7 to 8.7) | 16.4 (16.0 to 16.9) |
| r2n sent (5000) | run-f | 16.9 (15.9 to 18.0) | 8.1 (7.7 to 8.7) | 16.4 (16.0 to 16.9) |
| n2r sent (5000) | run-c-final | 7.0 (6.3 to 7.7) | 8.2 (8.0 to 8.6) | 28.2 (27.8 to 28.7) |
| n2r sent (5000) | run-e-final | 7.2 (6.5 to 8.0) | 8.5 (8.0 to 9.2) | 28.6 (28.1 to 29.3) |
| n2r sent (5000) | run-f-beam | 6.6 (5.9 to 7.4) | 8.8 (8.2 to 9.6) | 29.4 (28.6 to 30.6) |
| n2r sent (5000) | run-f-final | 6.6 (5.9 to 7.4) | 8.8 (8.2 to 9.6) | 29.4 (28.6 to 30.6) |
| n2r sent (5000) | run-f | 6.6 (5.9 to 7.4) | 8.8 (8.2 to 9.6) | 29.4 (28.6 to 30.6) |
| r2n unseen word (3526) | run-c-final | 45.8 (44.2 to 47.4) | 19.9 (19.0 to 20.7) | - |
| r2n unseen word (3526) | run-e-final | 44.0 (42.4 to 45.7) | 20.7 (19.8 to 21.4) | - |
| r2n unseen word (3526) | run-f-beam | 33.7 (32.2 to 35.2) | 23.0 (22.2 to 23.7) | - |
| r2n unseen word (3526) | run-f-final | 43.0 (41.4 to 44.6) | 21.2 (20.4 to 22.0) | - |
| r2n unseen word (3526) | run-f | 31.8 (30.5 to 33.3) | 24.4 (23.7 to 25.2) | - |
| n2r unseen word (1979) | run-c-final | 62.0 (59.9 to 64.1) | 10.5 (9.7 to 11.2) | - |
| n2r unseen word (1979) | run-e-final | 64.1 (62.0 to 66.2) | 9.9 (9.1 to 10.6) | - |
| n2r unseen word (1979) | run-f-beam | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |
| n2r unseen word (1979) | run-f-final | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |
| n2r unseen word (1979) | run-f | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (6617) inside sentences | run-c-final | 23.1 (21.9 to 24.2) |
| r2n unseen words (6617) inside sentences | run-e-final | 22.7 (21.6 to 23.8) |
| r2n unseen words (6617) inside sentences | run-f-beam | 23.1 (22.0 to 24.1) |
| r2n unseen words (6617) inside sentences | run-f-final | 23.1 (22.0 to 24.1) |
| r2n unseen words (6617) inside sentences | run-f | 23.1 (22.0 to 24.1) |
| n2r unseen words (6419) inside sentences | run-c-final | 36.0 (34.8 to 37.3) |
| n2r unseen words (6419) inside sentences | run-e-final | 34.8 (33.6 to 36.1) |
| n2r unseen words (6419) inside sentences | run-f-beam | 34.8 (33.6 to 36.0) |
| n2r unseen words (6419) inside sentences | run-f-final | 34.8 (33.6 to 36.0) |
| n2r unseen words (6419) inside sentences | run-f | 34.8 (33.6 to 36.0) |

## run-f-final minus run-c-final, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n word | exact | -3.8 to -1.1 |
| r2n word | cer | +0.5 to +1.8 |
| n2r word | exact | -2.2 to +1.1 |
| n2r word | cer | -0.8 to +0.3 |
| r2n sent | wer | -4.4 to -2.9 |
| r2n sent | cer | -3.8 to -2.1 |
| n2r sent | wer | +0.4 to +2.3 |
| n2r sent | cer | -0.1 to +1.3 |
| r2n unseen word | exact | -4.3 to -1.3 |
| r2n unseen word | cer | +0.5 to +2.0 |
| n2r unseen word | exact | -2.8 to +0.9 |
| n2r unseen word | cer | -0.6 to +0.7 |

## run-f-final minus run-e-final, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n word | exact | -1.8 to +0.7 |
| r2n word | cer | -0.3 to +1.0 |
| n2r word | exact | -4.3 to -1.0 |
| n2r word | cer | -0.2 to +1.0 |
| r2n sent | wer | -3.7 to -2.0 |
| r2n sent | cer | -3.6 to -1.5 |
| n2r sent | wer | +0.2 to +1.9 |
| n2r sent | cer | -0.1 to +0.9 |
| r2n unseen word | exact | -2.4 to +0.4 |
| r2n unseen word | cer | -0.2 to +1.3 |
| n2r unseen word | exact | -4.9 to -1.0 |
| n2r unseen word | cer | -0.0 to +1.3 |
