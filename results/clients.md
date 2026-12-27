# Client-count extension · LFBA only

The K=2 rows are reused from the fixed-seed comparison. K=4 and K=8 use finer feature partitions, not extra modalities. Each task uses one seed (TR-OP: 6105; KronoDroid: 7104). Compare methods at the same K: finer partitions also change how many features the malicious party holds.

Regenerate with `python verify_results.py --view clients`.

| Dataset | K | Attack | Method | CDA (%) | ASR (%) | CBDS (%) |
|---|---:|---|---|---:|---:|---:|
| TR-OP | 2 | LFBA | No-defense | 92.96 | 77.18 | 0.00 |
| TR-OP | 2 | LFBA | Matched-CE | 91.27 | 97.00 | 0.00 |
| TR-OP | 2 | LFBA | Trusted-FT | 93.73 | 73.27 | 9.62 |
| TR-OP | 2 | LFBA | Fine-Pruning | 93.73 | 64.26 | 28.59 |
| TR-OP | 2 | LFBA | FILTER | 95.00 | 94.59 | 0.00 |
| TR-OP | 2 | LFBA | Ours | 92.89 | 22.37 | 81.00 |
| TR-OP | 4 | LFBA | No-defense | 91.97 | 46.55 | 0.00 |
| TR-OP | 4 | LFBA | Matched-CE | 93.94 | 45.05 | 6.25 |
| TR-OP | 4 | LFBA | Trusted-FT | 93.38 | 55.41 | 0.00 |
| TR-OP | 4 | LFBA | Fine-Pruning | 93.80 | 48.80 | 0.00 |
| TR-OP | 4 | LFBA | FILTER | 92.75 | 40.69 | 22.33 |
| TR-OP | 4 | LFBA | Ours | 93.66 | 14.56 | 80.72 |
| TR-OP | 8 | LFBA | No-defense | 93.24 | 25.83 | 0.00 |
| TR-OP | 8 | LFBA | Matched-CE | 91.90 | 24.62 | 8.87 |
| TR-OP | 8 | LFBA | Trusted-FT | 93.59 | 35.89 | 0.00 |
| TR-OP | 8 | LFBA | Fine-Pruning | 94.15 | 29.88 | 0.00 |
| TR-OP | 8 | LFBA | FILTER | 91.83 | 31.68 | 0.00 |
| TR-OP | 8 | LFBA | Ours | 93.66 | 12.31 | 68.41 |
| KronoDroid | 2 | LFBA | No-defense | 96.75 | 73.11 | 0.00 |
| KronoDroid | 2 | LFBA | Matched-CE | 96.80 | 69.39 | 9.68 |
| KronoDroid | 2 | LFBA | Trusted-FT | 96.54 | 78.02 | 0.00 |
| KronoDroid | 2 | LFBA | Fine-Pruning | 96.68 | 78.59 | 0.00 |
| KronoDroid | 2 | LFBA | FILTER | 88.29 | 31.63 | 69.03 |
| KronoDroid | 2 | LFBA | Ours | 93.08 | 9.67 | 88.32 |
| KronoDroid | 4 | LFBA | No-defense | 96.55 | 49.92 | 0.00 |
| KronoDroid | 4 | LFBA | Matched-CE | 96.43 | 44.22 | 20.50 |
| KronoDroid | 4 | LFBA | Trusted-FT | 96.27 | 56.40 | 0.00 |
| KronoDroid | 4 | LFBA | Fine-Pruning | 96.08 | 29.70 | 57.40 |
| KronoDroid | 4 | LFBA | FILTER | 80.67 | 30.90 | 51.41 |
| KronoDroid | 4 | LFBA | Ours | 96.15 | 5.15 | 93.46 |
| KronoDroid | 8 | LFBA | No-defense | 96.54 | 30.58 | 0.00 |
| KronoDroid | 8 | LFBA | Matched-CE | 96.68 | 39.48 | 0.00 |
| KronoDroid | 8 | LFBA | Trusted-FT | 95.92 | 39.93 | 0.00 |
| KronoDroid | 8 | LFBA | Fine-Pruning | 95.56 | 25.49 | 28.46 |
| KronoDroid | 8 | LFBA | FILTER | 70.60 | 12.52 | 59.38 |
| KronoDroid | 8 | LFBA | Ours | 95.80 | 4.74 | 90.42 |
