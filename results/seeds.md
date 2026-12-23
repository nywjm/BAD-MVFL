# Security tasks · five paired training seeds

Mean ± sample standard deviation. The entity split and trusted IDs are held fixed. BadVFL-adapted and ShadowVFL-norm, where shown, denote the study's adapter and additional-information condition.

Regenerate with `python verify_results.py --view seeds`.

| Dataset | K | Attack | Method | CDA (%) | ASR (%) | CBDS (%) |
|---|---:|---|---|---:|---:|---:|
| TR-OP | 2 | LFBA | No-defense | 93.52 ± 0.41 | 87.18 ± 9.14 | 0.00 ± 0.00 |
| TR-OP | 2 | LFBA | Matched-CE | 93.08 ± 1.13 | 95.80 ± 2.06 | 0.99 ± 2.05 |
| TR-OP | 2 | LFBA | Trusted-FT | 93.68 ± 0.27 | 88.02 ± 9.17 | 3.76 ± 4.45 |
| TR-OP | 2 | LFBA | Fine-Pruning | 93.69 ± 0.25 | 85.80 ± 12.97 | 7.56 ± 12.11 |
| TR-OP | 2 | LFBA | FILTER | 94.08 ± 0.98 | 94.20 ± 3.57 | 3.26 ± 4.51 |
| TR-OP | 2 | LFBA | Ours | 92.24 ± 0.58 | 21.17 ± 0.76 | 83.66 ± 1.79 |
| TR-OP | 2 | BadVFL-adapted | No-defense | 93.34 ± 0.27 | 51.23 ± 4.59 | 0.00 ± 0.00 |
| TR-OP | 2 | BadVFL-adapted | Matched-CE | 93.17 ± 0.95 | 54.44 ± 6.66 | 2.05 ± 4.59 |
| TR-OP | 2 | BadVFL-adapted | Trusted-FT | 93.49 ± 0.59 | 54.17 ± 8.84 | 4.17 ± 7.64 |
| TR-OP | 2 | BadVFL-adapted | Fine-Pruning | 93.58 ± 0.37 | 50.06 ± 9.52 | 10.06 ± 11.65 |
| TR-OP | 2 | BadVFL-adapted | FILTER | 92.87 ± 1.14 | 45.32 ± 10.95 | 26.67 ± 18.77 |
| TR-OP | 2 | BadVFL-adapted | Ours | 92.08 ± 0.42 | 20.18 ± 1.74 | 73.00 ± 3.69 |
| TR-OP | 2 | ShadowVFL-norm | No-defense | 92.54 ± 2.08 | 72.55 ± 10.69 | 0.00 ± 0.00 |
| TR-OP | 2 | ShadowVFL-norm | Matched-CE | 93.45 ± 0.56 | 71.05 ± 9.34 | 5.21 ± 5.03 |
| TR-OP | 2 | ShadowVFL-norm | Trusted-FT | 93.21 ± 1.03 | 73.33 ± 14.01 | 10.01 ± 16.81 |
| TR-OP | 2 | ShadowVFL-norm | Fine-Pruning | 93.45 ± 1.09 | 71.68 ± 14.39 | 10.07 ± 17.86 |
| TR-OP | 2 | ShadowVFL-norm | FILTER | 92.27 ± 2.84 | 64.56 ± 10.09 | 19.87 ± 19.81 |
| TR-OP | 2 | ShadowVFL-norm | Ours | 92.34 ± 0.45 | 20.87 ± 2.22 | 80.02 ± 3.43 |
| KronoDroid | 2 | LFBA | No-defense | 96.80 ± 0.05 | 68.22 ± 9.97 | 0.00 ± 0.00 |
| KronoDroid | 2 | LFBA | Matched-CE | 96.69 ± 0.13 | 69.10 ± 14.19 | 6.62 ± 4.34 |
| KronoDroid | 2 | LFBA | Trusted-FT | 96.69 ± 0.17 | 74.05 ± 11.25 | 0.00 ± 0.00 |
| KronoDroid | 2 | LFBA | Fine-Pruning | 96.50 ± 0.18 | 69.21 ± 17.93 | 9.57 ± 15.96 |
| KronoDroid | 2 | LFBA | FILTER | 90.64 ± 1.45 | 27.91 ± 10.12 | 71.36 ± 7.80 |
| KronoDroid | 2 | LFBA | Ours | 93.43 ± 0.98 | 9.36 ± 1.44 | 88.33 ± 1.17 |
| KronoDroid | 2 | BadVFL-adapted | No-defense | 96.71 ± 0.14 | 67.67 ± 2.18 | 0.00 ± 0.00 |
| KronoDroid | 2 | BadVFL-adapted | Matched-CE | 96.67 ± 0.14 | 68.76 ± 6.91 | 7.33 ± 10.51 |
| KronoDroid | 2 | BadVFL-adapted | Trusted-FT | 96.68 ± 0.09 | 71.40 ± 4.51 | 1.01 ± 2.26 |
| KronoDroid | 2 | BadVFL-adapted | Fine-Pruning | 96.68 ± 0.09 | 73.52 ± 4.73 | 0.00 ± 0.00 |
| KronoDroid | 2 | BadVFL-adapted | FILTER | 88.87 ± 2.69 | 23.69 ± 4.43 | 74.85 ± 4.28 |
| KronoDroid | 2 | BadVFL-adapted | Ours | 94.15 ± 0.75 | 7.26 ± 0.52 | 90.77 ± 0.46 |
| KronoDroid | 2 | ShadowVFL-norm | No-defense | 96.73 ± 0.16 | 35.96 ± 4.83 | 0.00 ± 0.00 |
| KronoDroid | 2 | ShadowVFL-norm | Matched-CE | 96.80 ± 0.23 | 45.68 ± 11.44 | 0.47 ± 1.05 |
| KronoDroid | 2 | ShadowVFL-norm | Trusted-FT | 96.50 ± 0.10 | 38.51 ± 4.64 | 1.96 ± 4.38 |
| KronoDroid | 2 | ShadowVFL-norm | Fine-Pruning | 95.94 ± 0.69 | 30.28 ± 3.79 | 25.74 ± 12.31 |
| KronoDroid | 2 | ShadowVFL-norm | FILTER | 90.38 ± 1.36 | 23.14 ± 6.71 | 50.00 ± 14.93 |
| KronoDroid | 2 | ShadowVFL-norm | Ours | 93.89 ± 0.87 | 8.27 ± 1.39 | 83.59 ± 1.96 |
