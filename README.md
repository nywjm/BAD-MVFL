# BAD-MVFL

**Backdoor Attack Defense for Multimodal Vertical Federated Learning Based on Cross-Party Contextual Risk Minimization**

This repository provides the server-side defense objectives, a clean-input training example, and aggregate counts for auditing the two primary security tasks: **TR-OP** and **KronoDroid**. The experiments simulate vertical feature partitioning. They are not live deployments.

**What can I reproduce here?** You can recompute the reported binary test metrics from counts and inspect how gradients flow through the defense. The training example does not recreate attacked test models. The three multiclass benchmarks and the five-dataset average in Table II are outside this release.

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
| Table I: data splits | [Preparation and exclusions](docs/DATA.md) | [TR-OP](configs/tr_op.json) · [KronoDroid](configs/kronodroid.json) |
| Table II: two primary datasets only | [Fixed-seed test results](results/main.md) | `python verify_results.py --view main` |
| Table III: training-seed stability | [Means and sample SDs](results/seeds.md) | `python verify_results.py --view seeds` |
| Table IV: 2, 4 and 8 clients under LFBA | [Client counts](results/clients.md) | `python verify_results.py --view clients` |
| Fig. 2: role swap | [KronoDroid, 10 epochs, Dev](results/dev_roles.csv) | Display rows flagged `plotted=True` |
| Fig. 3: sensitivity | [Both tasks, 100 epochs, Dev](results/dev_sensitivity.csv) | The default is reused across the three sweeps |
| Supplementary numerical check | [FILTER denominator sensitivity](results/numeric.md) | `python verify_results.py --view numeric` |

The [main counts](results/test_counts.csv) and [additional counts](results/filter_numeric.csv) are aggregate confusion matrices, not individual predictions. The two-client fixed-seed results are included in the five-seed data; the two-client LFBA rows are also the reference for Table IV. Do not count these overlaps as independent repetitions.

The development CSVs are descriptive records, not additional test repetitions. Separate source results for the ablations, restricted-feedback experiment and timing measurements are not included here.

## Selected results

**LFBA, five paired training seeds on a fixed test split.** Entries give the mean (%) ± sample standard deviation (percentage points). Higher CDA and CBDS and lower ASR are preferred. No defense is the attacked model without a defense.

| Dataset (LFBA) | Training method | CDA ↑ | ASR ↓ | CBDS ↑ |
|---|---|---:|---:|---:|
| TR-OP | No defense | 93.52 ± 0.41 | 87.18 ± 9.14 | 0.00 ± 0.00 |
| TR-OP | Ours | 92.24 ± 0.58 | 21.17 ± 0.76 | 83.66 ± 1.79 |
| KronoDroid | No defense | 96.80 ± 0.05 | 68.22 ± 9.97 | 0.00 ± 0.00 |
| KronoDroid | Ours | 93.43 ± 0.98 | 9.36 ± 1.44 | 88.33 ± 1.17 |

See [all six methods under all three conditions](results/seeds.md). The single-seed numbers in [Table II's security subset](results/main.md) differ from these five-seed means. In the CSVs, `BadVFL-adapted` denotes the study's adapter and `ShadowVFL-norm` denotes a condition with additional access to another party's representation norm.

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
