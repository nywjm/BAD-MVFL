# Evaluation protocol and release boundaries

## Training

Ordinary and trusted entities are disjoint. Membership is fixed across seeds. The server sees embeddings and labels, not a list of affected entities or the malicious party. Trusted labels do not imply that a party's encoder is clean.

- The original two local MLPs have widths 320/160/80/40 and 500/250/125/60 with ReLU. The fusion MLP is 100/64/2, with ReLU after its first layer.
- Ordinary batch size 256; three Adam optimizers for two parties and a server (lr 0.001, no weight decay). One epoch of ordinary CE is included in the 100 epochs. From epoch 2 the risk branch uses ordinary/trusted direct weights 0.25/0.50 and contextual weights 0.125 each. This specifies server supervision, not identical client behavior across attacks.
- Anchors have label 1. For each anchor, sample eight
  distinct donors from the ordinary batch, excluding
  the anchor itself. Replace one received representation
  at a time and use the same donors across directions.
  Take the maximum sampled cross-entropy loss within
  each direction and average these maxima across
  directions. Average anchor risks separately for the
  trusted and ordinary sources. Minimize the joint
  objective with nominal class-mass correction.
  Gradients propagate through both anchor and donor
  representations. No additional contexts are required
  at inference.
- For K=4 or 8, divide each original view into K/2 contiguous blocks (floor boundaries). Keep the total embedding width 100. These blocks are not new modalities. Only LFBA was evaluated in this extension; the available affected coordinates vary by block. The K=2 rows are shared with the default seed, not new repetitions.

### Direction names and reference code

In the binary paper notation, `keep0` retains the anchor's first slot and `keep1` retains its second. The intermediate tensor returned by [binary.context_grid](../defense/binary.py) stacks **keep1 first, then keep0**: index 0 replaces slot 0; index 1 replaces slot 1. This is replacement order, not the retained-party numbering in Fig. 2. Averaging both directions gives the same aggregate regardless of their order.

In the primary two-client experiments the second party was the malicious party, except in the explicit role swap. In the multi-client experiment this was the party holding the first block of the second modality. These assignments describe evaluation conditions, not inputs to the defense.

[train.py](../train.py) is a clean-input reference implementation. Its `plain` run is not the attacked no-defense reference from the tables. The default binary trainer uses 8 contexts per direction, both risk coefficients equal to 0.125, and the full trusted set. It does not provide a CLI to rerun the development sweeps.

## How to audit the results

[Main counts](../results/test_counts.csv) cover five seeds for two tasks, three conditions and six methods (180 rows), and 24 additional K=4/8 rows. [Additional counts](../results/filter_numeric.csv) contain only the six paired diagnostic rows. The seed list and reference dimensions live in [TR-OP](../configs/tr_op.json) and [KronoDroid](../configs/kronodroid.json). The first seed is the main single-seed result.

Each count suffix is true class then predicted class. The four prefixes distinguish attacked training (`trained`) from no-attack training (`control`), each evaluated on normal and triggered inputs. No-defense refers to an attacked model without a defense. It is not the no-attack control. Numbers are aggregated over entities, not individual predictions.

CDA is normal accuracy. ASR is the fraction of *all* malicious entities classified as benign under the corresponding trigger, including originally misclassified cases. For the same task, client count, condition and seed, use the attacked no-defense row as reference. Utility is the minimum of 1 and the retention ratios for CDA, benign recall and malicious recall. Suppression is one minus the ASR ratio, clipped to [0,1]. CBDS is 100 times the harmonic mean of utility and suppression; it is zero when both vanish, undefined for an invalid baseline denominator. Average the per-seed scores, not the ratios of means. Standard deviations use n−1. No statistical significance or new data splits are implied.

Development CSVs are separate. Sensitivity uses the two primary seeds, LFBA and 100 epochs; the same default point appears once per sweep. R0/R1 denote benign/malicious recall. The role swap uses KronoDroid seed 7105, 10 epochs on Dev, with keep0/keep1 indicating the retained anchor. Matched CE is included even though it is not plotted.

### What the checker covers

[verify_results.py](../verify_results.py) validates keys, nonnegative counts, class totals and three metrics in the two count CSVs. The `--view` options print tables; they do not parse the published Markdown files. A successful check alone cannot detect a manual edit to a Markdown table or verify the historical training runs.

The Dev tables contain summary statistics, not the confusion counts accepted by the checker. Fig. 2 uses the `plotted=True` rows. In Fig. 3, the same default result appears in three sweeps per task. There are 22 plotted rows but only 18 distinct task–configuration pairs. Do not use independent Test counts as denominators for development CBDS.

## Scope and attribution

- Methods: ordinary no-defense, matched CE (same supervision and class calibration but no slot replacement), trusted head fine-tuning, Fine-Pruning adapted to the server head, [FILTER](https://github.com/Rainysponge/FILTER/tree/FILTER) and our method. The two frozen-client controls fine-tune the server head for ten additional epochs using batches of 32. Fine-Pruning orders units by ascending mean activation on trusted inputs and allows a drop in trusted accuracy of at most four percentage points. FILTER uses its late training procedure in the final 16 epochs and the student readout. FILTER-numeric is a separate stability diagnostic, not a substitute selected by scores.
- Conditions: LFBA, a BadVFL adapter, and a team ShadowVFL variant with additional access to the other party's representation norm. These are distinct knowledge settings. Only paired comparisons within a setting are intended.
- This repository implements our objectives, matched CE, and a clean local training harness. It reports, but does not vendor or execute, third-party baseline or attack implementations. Archive access, attack-inclusive orchestration, exact split identifiers and trained checkpoints are not included. Recomputing metrics verifies arithmetic, not provenance of every prediction.
- The multiclass extension uses all-class anchors instead of the binary positive-class rule. Do not infer performance on the three extension datasets from the two security tasks. No multiclass benchmark totals or five-dataset averages are claimed here.
- Use the original dataset sites and respect third-party terms. This distribution does not grant rights to any external data or software.
