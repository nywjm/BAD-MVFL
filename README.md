# BAD-MVFL

**Backdoor Attack Defense for Multimodal Vertical Federated Learning Based on Cross-Party Contextual Risk Minimization**

This repository provides the server-side defense objectives, a clean-input training example, and aggregate counts for auditing the two primary security tasks: **TR-OP** and **KronoDroid**. The experiments simulate vertical feature partitioning. They are not live deployments.

**What can I reproduce here?** You can recompute the reported binary test metrics from counts and inspect how gradients flow through the defense. The training example does not recreate attacked test models. The three multiclass benchmarks and the five-dataset average in Table 2 are outside this release.

[Paper-to-file map](#paper-to-file-map) · [Data preparation](docs/DATA.md) · [Protocol and metrics](docs/PROTOCOL.md) · [Training example](#training-example)

## Verify the reported numbers

Run from the repository root with Python 3.10. This check uses the standard library only. No data download, PyTorch or GPU is needed.

```bash
python verify_results.py
```

Expected output:

```text
PASS: 204 unique main results + 6 FILTER diagnostics; CDA, ASR and CBDS verified.
```

The check recalculates CDA, ASR and CBDS for **180 two-client rows plus 24 additional multi-client rows**, and for **6 separate FILTER diagnostics**. It checks the CSVs, not the rendered Markdown, development results, model provenance or a new training run. Use the commands below to regenerate the numerical tables.

## Paper-to-file map

| Paper result | Available evidence | How to inspect it |
|---|---|---|
| Table 1: data splits | [Preparation and exclusions](docs/DATA.md) | [TR-OP](configs/tr_op.json) · [KronoDroid](configs/kronodroid.json) |
| Table 2: two primary datasets only | [Fixed-seed test results](results/main.md) | `python verify_results.py --view main` |
| Table 3: training-seed stability | [Means and sample SDs](results/seeds.md) | `python verify_results.py --view seeds` |
| Table 4: 2, 4 and 8 clients under LFBA | [Client counts](results/clients.md) | `python verify_results.py --view clients` |
| Fig. 2: role swap | [KronoDroid, 10 epochs, Dev](results/dev_roles.csv) | Display rows flagged `plotted=True` |
| Fig. 3: sensitivity | [Both tasks, 100 epochs, Dev](results/dev_sensitivity.csv) | The default is reused across the three sweeps |
| Supplementary numerical check | [FILTER denominator sensitivity](results/numeric.md) | `python verify_results.py --view numeric` |

The [main counts](results/test_counts.csv) and [additional counts](results/filter_numeric.csv) are aggregate confusion matrices, not individual predictions. The two-client fixed-seed results are included in the five-seed data; the two-client LFBA rows are also the reference for Table 4. Do not count these overlaps as independent repetitions.

The development CSVs are descriptive records, not additional test repetitions. Separate source results for the ablations, restricted-feedback experiment and timing measurements are not included here.

## Selected results

The following results summarize five paired training seeds
on fixed independent test sets. Entries report mean attack
success rate (ASR) and class-aware balanced defense score
(CBDS), both expressed as percentages.

| Dataset | Attack | No defense ASR ↓ | FILTER ASR ↓ | BAD-MVFL ASR ↓ | FILTER CBDS ↑ | BAD-MVFL CBDS ↑ |
|---|---|---:|---:|---:|---:|---:|
| TR-OP | LFBA | 87.18 | 94.20 | **21.17** | 3.26 | **83.66** |
| TR-OP | BadVFL-adapted | 51.23 | 45.32 | **20.18** | 26.67 | **73.00** |
| TR-OP | ShadowVFL-norm | 72.55 | 64.56 | **20.87** | 19.87 | **80.02** |
| KronoDroid | LFBA | 68.22 | 27.91 | **9.36** | 71.36 | **88.33** |
| KronoDroid | BadVFL-adapted | 67.67 | 23.69 | **7.26** | 74.85 | **90.77** |
| KronoDroid | ShadowVFL-norm | 35.96 | 23.14 | **8.27** | 50.00 | **83.59** |

Mean clean data accuracy (CDA) decreased by 0.20–3.37
percentage points relative to the corresponding undefended
models. Class-specific utility losses are not fully reflected
in overall accuracy.

See [complete five-seed results](results/seeds.md) for
all six methods, CDA, ASR, CBDS and sample standard
deviations.

The [fixed-seed results](results/main.md) correspond to
the two primary datasets in Table 2. BadVFL-adapted
denotes the study's adapter, and ShadowVFL-norm denotes
a setting with additional access to another party's
representation norm.

## How BAD-MVFL works

For each binary malicious-class anchor, the server replaces one representation at a time and retains the other slots and the anchor label. It takes the maximum sampled loss within each direction, then averages across directions. Class-mass correction accounts for the added supervision. The server uses training labels and 334 trusted entities per primary task; it does not need the malicious party's identity. Inference uses the original aligned inputs.

- [Binary objective](defense/binary.py) · [Matched-information CE](defense/matched_ce.py)
- [Multi-client objective](defense/multiparty.py) · [Multiclass objective](defense/multiclass.py) · [Unit tests](tests/test_defense.py)

## Training example

The reference training environment used Python 3.10.8, PyTorch 2.0.1, NumPy 1.26.0 and CUDA 11.8. The local demo defaults to CPU.

```bash
conda create -n vfl-context python=3.10 -y
conda activate vfl-context
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

```bash
python train.py --smoke
python train.py --smoke --dataset KronoDroid --clients 4
python train.py --smoke --dataset TR-OP --clients 8 --method ours
python train.py --smoke --dataset TR-OP --clients 8 --method matched
```

The smoke examples use artificial features and two epochs. They check computations, not paper accuracy. The multiclass objective is available for inspection and unit tests; the command-line trainer accepts only the two binary datasets.

After [preparing the features](docs/DATA.md), run the clean-input example with either dataset:

```bash
python train.py --dataset TR-OP --data data/tr_op --method ours
python train.py --dataset KronoDroid --data data/kronodroid --method ours
```

Use `--method matched` or `--method plain` for the clean-input controls. The trainer prints **Dev accuracy only**. Raw data, entity-level predictions, historical attack drivers, third-party training pipelines and model checkpoints are not distributed. Consult the [evaluation protocol](docs/PROTOCOL.md) for the boundaries of each comparison.
