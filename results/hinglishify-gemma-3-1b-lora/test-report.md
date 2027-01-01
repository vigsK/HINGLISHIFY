# Hinglishify-Gemma-3-1B-LoRA on the test set

Scored on 31 December 2026, for comparison only: an earlier model was the final one then.

## test, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (4442) | lora-beam | 38.1 (36.7 to 39.6) | 21.3 (20.6 to 22.1) | - |
| r2n word (4442) | lora-final | 47.7 (46.1 to 49.3) | 19.3 (18.5 to 20.1) | - |
| r2n word (4442) | lora | 36.3 (34.9 to 37.8) | 22.6 (21.9 to 23.4) | - |
| n2r word (2500) | lora-beam | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| n2r word (2500) | lora-final | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| n2r word (2500) | lora | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| r2n sent (5000) | lora-beam | 17.9 (16.9 to 19.0) | 7.9 (7.7 to 8.3) | 15.8 (15.4 to 16.2) |
| r2n sent (5000) | lora-final | 17.9 (16.9 to 19.0) | 7.9 (7.7 to 8.3) | 15.8 (15.4 to 16.2) |
| r2n sent (5000) | lora | 17.9 (16.9 to 19.0) | 7.9 (7.7 to 8.3) | 15.8 (15.4 to 16.2) |
| n2r sent (5000) | lora-beam | 6.8 (6.1 to 7.6) | 8.8 (8.3 to 9.6) | 29.0 (28.2 to 30.2) |
| n2r sent (5000) | lora-final | 6.8 (6.1 to 7.6) | 8.8 (8.3 to 9.6) | 29.0 (28.2 to 30.2) |
| n2r sent (5000) | lora | 6.8 (6.1 to 7.6) | 8.8 (8.3 to 9.6) | 29.0 (28.2 to 30.2) |
| r2n unseen word (3526) | lora-beam | 33.7 (32.2 to 35.2) | 23.0 (22.2 to 23.7) | - |
| r2n unseen word (3526) | lora-final | 43.0 (41.4 to 44.6) | 21.2 (20.4 to 22.0) | - |
| r2n unseen word (3526) | lora | 31.8 (30.5 to 33.3) | 24.4 (23.7 to 25.2) | - |
| n2r unseen word (1979) | lora-beam | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |
| n2r unseen word (1979) | lora-final | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |
| n2r unseen word (1979) | lora | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |

## test, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (4442) | lora-beam | 38.1 (36.7 to 39.6) | 21.3 (20.6 to 22.1) | - |
| r2n word (4442) | lora-final | 47.7 (46.1 to 49.3) | 19.3 (18.5 to 20.1) | - |
| r2n word (4442) | lora | 36.3 (34.9 to 37.8) | 22.6 (21.9 to 23.4) | - |
| n2r word (2500) | lora-beam | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| n2r word (2500) | lora-final | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| n2r word (2500) | lora | 63.2 (61.5 to 65.0) | 10.1 (9.4 to 10.7) | - |
| r2n sent (5000) | lora-beam | 16.9 (15.9 to 18.0) | 8.1 (7.7 to 8.7) | 16.4 (16.0 to 16.9) |
| r2n sent (5000) | lora-final | 16.9 (15.9 to 18.0) | 8.1 (7.7 to 8.7) | 16.4 (16.0 to 16.9) |
| r2n sent (5000) | lora | 16.9 (15.9 to 18.0) | 8.1 (7.7 to 8.7) | 16.4 (16.0 to 16.9) |
| n2r sent (5000) | lora-beam | 6.6 (5.9 to 7.4) | 8.8 (8.2 to 9.6) | 29.4 (28.6 to 30.6) |
| n2r sent (5000) | lora-final | 6.6 (5.9 to 7.4) | 8.8 (8.2 to 9.6) | 29.4 (28.6 to 30.6) |
| n2r sent (5000) | lora | 6.6 (5.9 to 7.4) | 8.8 (8.2 to 9.6) | 29.4 (28.6 to 30.6) |
| r2n unseen word (3526) | lora-beam | 33.7 (32.2 to 35.2) | 23.0 (22.2 to 23.7) | - |
| r2n unseen word (3526) | lora-final | 43.0 (41.4 to 44.6) | 21.2 (20.4 to 22.0) | - |
| r2n unseen word (3526) | lora | 31.8 (30.5 to 33.3) | 24.4 (23.7 to 25.2) | - |
| n2r unseen word (1979) | lora-beam | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |
| n2r unseen word (1979) | lora-final | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |
| n2r unseen word (1979) | lora | 61.1 (59.1 to 63.2) | 10.5 (9.8 to 11.3) | - |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (6617) inside sentences | lora-beam | 23.1 (22.0 to 24.1) |
| r2n unseen words (6617) inside sentences | lora-final | 23.1 (22.0 to 24.1) |
| r2n unseen words (6617) inside sentences | lora | 23.1 (22.0 to 24.1) |
| n2r unseen words (6419) inside sentences | lora-beam | 34.8 (33.6 to 36.0) |
| n2r unseen words (6419) inside sentences | lora-final | 34.8 (33.6 to 36.0) |
| n2r unseen words (6419) inside sentences | lora | 34.8 (33.6 to 36.0) |

