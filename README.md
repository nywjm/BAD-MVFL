# BAD-MVFL: Backdoor Attack Defense for Multimodal Vertical Federated Learning Based on Cross-Party Contextual Risk Minimization

This repository contains the server-side defense, a local training example and audit scripts for the two security tasks in our study. In each sampled context the server replaces one party's representation, retains the other slots and keeps the anchor's label. It minimizes the largest sampled loss within each direction, then averages over directions. Class-mass correction accounts for the added positive supervision. At inference the classifier uses the original aligned inputs.

**Scope.** The main experiments are phishing detection on TR-OP and Android malware classification on KronoDroid. We simulate feature partitioning, not a live deployment. The server has ordinary labels and 334 trusted training entities per task. It does not need the malicious party's identity. See [Protocol](docs/PROTOCOL.md) and [Data preparation](docs/DATA.md).

## Quick check — no packages, data download or GPU

From the repository root with Python 3.10:

```bash
python verify_results.py
python verify_results.py --view seeds
```

The first command checks 204 distinct security-task results and six separate diagnostic results against aggregate confusion counts. It should print `PASS`. The second prints mean and sample standard deviation across the five paired training seeds. This is a **metric audit**, not retraining.

## Setup

The reference training environment used Python 3.10.8, PyTorch 2.0.1, NumPy 1.26.0 and CUDA 11.8. The local demo defaults to CPU.

```bash
conda create -n vfl-context python=3.10 -y
conda activate vfl-context
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Run the defense

```bash
python train.py --smoke
python train.py --smoke --dataset KronoDroid --clients 4
python train.py --smoke --dataset TR-OP --clients 8 --method matched
```

These smoke tests use artificial features, one warm-up epoch and one training epoch. They exercise the gradient-return path without reporting synthetic accuracy as evidence.

With [prepared features](docs/DATA.md), run a clean-input reference experiment:

```bash
python train.py --dataset TR-OP --data data/tr_op --method ours
python train.py --dataset KronoDroid --data data/kronodroid --method matched
```

Use `--method plain` for ordinary cross-entropy. These commands print development accuracy. The runner does not produce attacked Test metrics. Historical attack drivers, third-party baselines, trained models and entity-level data are not distributed.

## Results

The following are **five-seed means ± sample SD** in percentage points, evaluated on the same fixed Test split for each task. The table shows one attack condition. All other conditions and controls, including unfavorable outcomes, are available for these two tasks below.

| Dataset (LFBA) | Training method | CDA ↑ | ASR ↓ | CBDS ↑ |
|---|---|---:|---:|---:|
| TR-OP | No defense | 93.52 ± 0.41 | 87.18 ± 9.14 | 0.00 ± 0.00 |
| TR-OP | Ours | 92.24 ± 0.58 | 21.17 ± 0.76 | 83.66 ± 1.79 |
| KronoDroid | No defense | 96.80 ± 0.05 | 68.22 ± 9.97 | 0.00 ± 0.00 |
| KronoDroid | Ours | 93.43 ± 0.98 | 9.36 ± 1.44 | 88.33 ± 1.17 |

| Evidence | Contents | Command / data |
|---|---|---|
| [Fixed seed](results/main.md) | Security subset of Table II | `python verify_results.py --view main` |
| [Five seeds](results/seeds.md) | 2 tasks × 3 conditions × 6 methods × 5 seeds | `python verify_results.py --view seeds` |
| [Clients](results/clients.md) | K = 2, 4, 8; one seed per task | `python verify_results.py --view clients` |
| [FILTER sensitivity](results/numeric.md) | Original vs numerical check | `python verify_results.py --view numeric` |
| Development only | Not additional Test repetitions | [Sensitivity](results/dev_sensitivity.csv), [role swap](results/dev_roles.csv) |

## Coverage and attribution

The package includes [binary](defense/binary.py), [multi-client](defense/multiparty.py) and [multiclass](defense/multiclass.py) objectives. The multiclass implementation is provided for inspection and tests, **not** as a verified five-dataset results release. See [scope, baselines and attribution](docs/PROTOCOL.md#scope-and-attribution). No acceptance or publication status is implied.
