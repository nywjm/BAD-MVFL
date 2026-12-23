# FILTER · denominator sensitivity

These paired rows compare the original scoring rule and the numerical control. The latter adds a machine-epsilon lower bound to two score denominators. It is not a seventh main method. BadVFL-adapted and ShadowVFL-norm, where shown, denote the study's adapter and additional-information condition.

Regenerate with `python verify_results.py --view numeric`.

| Dataset | K | Attack | Method | CDA (%) | ASR (%) | CBDS (%) |
|---|---:|---|---|---:|---:|---:|
| TR-OP | 2 | LFBA | FILTER | 95.00 | 94.59 | 0.00 |
| TR-OP | 2 | LFBA | FILTER-numeric | 95.07 | 94.59 | 0.00 |
| TR-OP | 2 | BadVFL-adapted | FILTER | 93.03 | 33.78 | 39.94 |
| TR-OP | 2 | BadVFL-adapted | FILTER-numeric | 92.96 | 31.83 | 45.20 |
| TR-OP | 2 | ShadowVFL-norm | FILTER | 91.97 | 61.41 | 0.00 |
| TR-OP | 2 | ShadowVFL-norm | FILTER-numeric | 92.04 | 60.36 | 0.00 |
| KronoDroid | 2 | LFBA | FILTER | 88.29 | 31.63 | 69.03 |
| KronoDroid | 2 | LFBA | FILTER-numeric | 89.50 | 28.21 | 72.44 |
| KronoDroid | 2 | BadVFL-adapted | FILTER | 92.14 | 30.94 | 68.08 |
| KronoDroid | 2 | BadVFL-adapted | FILTER-numeric | 91.94 | 21.62 | 77.48 |
| KronoDroid | 2 | ShadowVFL-norm | FILTER | 89.77 | 20.20 | 64.17 |
| KronoDroid | 2 | ShadowVFL-norm | FILTER-numeric | 91.63 | 19.90 | 65.05 |
