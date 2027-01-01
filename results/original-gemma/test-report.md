# The original Gemma on the test set, with no examples and with 5

## test, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (4442) | original-few | 11.7 (10.7 to 12.6) | 47.9 (47.0 to 48.8) | - |
| r2n word (4442) | original-zero | 6.9 (6.2 to 7.7) | 62.2 (61.0 to 63.3) | - |
| n2r word (2500) | original-few | 27.8 (26.3 to 29.6) | 29.8 (28.8 to 30.8) | - |
| n2r word (2500) | original-zero | 5.6 (4.8 to 6.5) | 81.9 (80.5 to 83.4) | - |
| r2n sent (5000) | original-few | 1.1 (0.9 to 1.5) | 77.6 (74.7 to 80.4) | 94.4 (91.2 to 97.5) |
| r2n sent (5000) | original-zero | 0.8 (0.6 to 1.1) | 73.3 (71.9 to 74.8) | 89.7 (88.2 to 91.2) |
| n2r sent (5000) | original-few | 1.3 (1.0 to 1.6) | 56.4 (55.2 to 57.6) | 77.8 (76.6 to 78.9) |
| n2r sent (5000) | original-zero | 0.4 (0.2 to 0.5) | 76.3 (75.4 to 77.2) | 96.2 (95.1 to 97.4) |
| r2n unseen word (3526) | original-few | 10.5 (9.5 to 11.5) | 48.2 (47.2 to 49.2) | - |
| r2n unseen word (3526) | original-zero | 6.5 (5.8 to 7.3) | 62.3 (60.9 to 63.6) | - |
| n2r unseen word (1979) | original-few | 29.3 (27.3 to 31.3) | 27.4 (26.3 to 28.6) | - |
| n2r unseen word (1979) | original-zero | 5.7 (4.6 to 6.7) | 81.1 (79.4 to 82.9) | - |

## test, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (4442) | original-few | 11.7 (10.7 to 12.6) | 47.9 (47.0 to 48.8) | - |
| r2n word (4442) | original-zero | 6.9 (6.2 to 7.7) | 62.2 (61.0 to 63.4) | - |
| n2r word (2500) | original-few | 27.8 (26.3 to 29.6) | 29.8 (28.8 to 30.8) | - |
| n2r word (2500) | original-zero | 5.6 (4.8 to 6.5) | 82.1 (80.6 to 83.6) | - |
| r2n sent (5000) | original-few | 1.0 (0.8 to 1.3) | 77.4 (74.5 to 80.2) | 94.8 (91.5 to 97.8) |
| r2n sent (5000) | original-zero | 0.8 (0.6 to 1.1) | 73.0 (71.7 to 74.5) | 89.6 (88.3 to 91.1) |
| n2r sent (5000) | original-few | 1.3 (1.0 to 1.6) | 56.2 (55.0 to 57.4) | 77.8 (76.7 to 79.0) |
| n2r sent (5000) | original-zero | 0.4 (0.2 to 0.5) | 76.4 (75.4 to 77.3) | 94.8 (93.8 to 95.9) |
| r2n unseen word (3526) | original-few | 10.5 (9.5 to 11.5) | 48.2 (47.2 to 49.2) | - |
| r2n unseen word (3526) | original-zero | 6.5 (5.8 to 7.3) | 62.3 (60.9 to 63.7) | - |
| n2r unseen word (1979) | original-few | 29.3 (27.3 to 31.3) | 27.4 (26.3 to 28.6) | - |
| n2r unseen word (1979) | original-zero | 5.7 (4.6 to 6.7) | 81.3 (79.6 to 83.2) | - |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (6617) inside sentences | original-few | 4.6 (4.0 to 5.3) |
| r2n unseen words (6617) inside sentences | original-zero | 5.7 (5.1 to 6.4) |
| n2r unseen words (6419) inside sentences | original-few | 13.1 (12.1 to 14.0) |
| n2r unseen words (6419) inside sentences | original-zero | 6.9 (6.1 to 7.6) |

