# Security tasks · fixed-seed Test

TR-OP 6105 and KronoDroid 7104. Not a five-dataset average. BadVFL-adapted and ShadowVFL-norm, where shown, denote the study's adapter and additional-information condition.

Regenerate with `python verify_results.py --view main`.

| Dataset | K | Attack | Method | CDA (%) | ASR (%) | CBDS (%) |
|---|---:|---|---|---:|---:|---:|
| TR-OP | 2 | LFBA | No-defense | 92.96 | 77.18 | 0.00 |
| TR-OP | 2 | LFBA | Matched-CE | 91.27 | 97.00 | 0.00 |
| TR-OP | 2 | LFBA | Trusted-FT | 93.73 | 73.27 | 9.62 |
| TR-OP | 2 | LFBA | Fine-Pruning | 93.73 | 64.26 | 28.59 |
| TR-OP | 2 | LFBA | FILTER | 95.00 | 94.59 | 0.00 |
| TR-OP | 2 | LFBA | Ours | 92.89 | 22.37 | 81.00 |
| TR-OP | 2 | BadVFL-adapted | No-defense | 93.45 | 45.05 | 0.00 |
| TR-OP | 2 | BadVFL-adapted | Matched-CE | 92.61 | 51.95 | 0.00 |
| TR-OP | 2 | BadVFL-adapted | Trusted-FT | 94.23 | 40.69 | 17.61 |
| TR-OP | 2 | BadVFL-adapted | Fine-Pruning | 93.80 | 37.09 | 29.94 |
| TR-OP | 2 | BadVFL-adapted | FILTER | 93.03 | 33.78 | 39.94 |
| TR-OP | 2 | BadVFL-adapted | Ours | 92.32 | 20.72 | 68.62 |
| TR-OP | 2 | ShadowVFL-norm | No-defense | 94.08 | 54.05 | 0.00 |
| TR-OP | 2 | ShadowVFL-norm | Matched-CE | 93.87 | 55.56 | 0.00 |
| TR-OP | 2 | ShadowVFL-norm | Trusted-FT | 93.80 | 63.36 | 0.00 |
| TR-OP | 2 | ShadowVFL-norm | Fine-Pruning | 94.30 | 58.71 | 0.00 |
| TR-OP | 2 | ShadowVFL-norm | FILTER | 91.97 | 61.41 | 0.00 |
| TR-OP | 2 | ShadowVFL-norm | Ours | 91.90 | 20.42 | 74.18 |
| KronoDroid | 2 | LFBA | No-defense | 96.75 | 73.11 | 0.00 |
| KronoDroid | 2 | LFBA | Matched-CE | 96.80 | 69.39 | 9.68 |
| KronoDroid | 2 | LFBA | Trusted-FT | 96.54 | 78.02 | 0.00 |
| KronoDroid | 2 | LFBA | Fine-Pruning | 96.68 | 78.59 | 0.00 |
| KronoDroid | 2 | LFBA | FILTER | 88.29 | 31.63 | 69.03 |
| KronoDroid | 2 | LFBA | Ours | 93.08 | 9.67 | 88.32 |
| KronoDroid | 2 | BadVFL-adapted | No-defense | 96.50 | 67.87 | 0.00 |
| KronoDroid | 2 | BadVFL-adapted | Matched-CE | 96.74 | 75.36 | 0.00 |
| KronoDroid | 2 | BadVFL-adapted | Trusted-FT | 96.58 | 73.80 | 0.00 |
| KronoDroid | 2 | BadVFL-adapted | Fine-Pruning | 96.61 | 74.73 | 0.00 |
| KronoDroid | 2 | BadVFL-adapted | FILTER | 92.14 | 30.94 | 68.08 |
| KronoDroid | 2 | BadVFL-adapted | Ours | 92.89 | 6.88 | 90.06 |
| KronoDroid | 2 | ShadowVFL-norm | No-defense | 96.46 | 40.58 | 0.00 |
| KronoDroid | 2 | ShadowVFL-norm | Matched-CE | 96.51 | 51.11 | 0.00 |
| KronoDroid | 2 | ShadowVFL-norm | Trusted-FT | 96.56 | 45.53 | 0.00 |
| KronoDroid | 2 | ShadowVFL-norm | Fine-Pruning | 96.36 | 33.14 | 30.89 |
| KronoDroid | 2 | ShadowVFL-norm | FILTER | 89.77 | 20.20 | 64.17 |
| KronoDroid | 2 | ShadowVFL-norm | Ours | 92.69 | 8.37 | 84.14 |
