# Evaluation protocol and release boundaries

## Training

Ordinary and trusted entities are disjoint. Membership is fixed across seeds. The server sees embeddings and labels, not a list of affected entities or the malicious party. Trusted labels do not imply that a party's encoder is clean.

- The original two local MLPs have widths 320/160/80/40 and 500/250/125/60 with ReLU. The fusion MLP is 100/64/2, with ReLU after its first layer.
- Ordinary batch size 256; three Adam optimizers for two parties and a server (lr 0.001, no weight decay). One epoch of ordinary CE is included in the 100 epochs. From epoch 2 the risk branch uses ordinary/trusted direct weights 0.25/0.50 and contextual weights 0.125 each. This specifies server supervision, not identical client behavior across attacks.
- Anchors have label 1. Per anchor, sample eight distinct ordinary donors, never itself. Replace one received slot at a time using the same donors across directions. Maximize sampled loss within direction, average over directions and anchors, and preserve the nominal class weights via correction. Donor gradients flow. No extra contexts are required at inference.
- For K=4 or 8, divide each original view into K/2 contiguous blocks (floor boundaries). Keep the total embedding width 100. These blocks are not new modalities. Only LFBA was evaluated in this extension; the available affected coordinates vary by block. The K=2 rows are shared with the default seed, not new repetitions.

## How to audit the results

[Main counts](../results/test_counts.csv) cover five seeds for two tasks, three conditions and six methods (180 rows), and 24 additional K=4/8 rows. [Additional counts](../results/filter_numeric.csv) contain only the six paired diagnostic rows. The seed list and reference dimensions live in [TR-OP](../configs/tr_op.json) and [KronoDroid](../configs/kronodroid.json). The first seed is the main single-seed result.

Each count suffix is true class then predicted class. The four prefixes distinguish attacked training (`trained`) from no-attack training (`control`), each evaluated on normal and triggered inputs. No-defense refers to an attacked model without a defense. It is not the no-attack control. Numbers are aggregated over entities, not individual predictions.

CDA is normal accuracy. ASR is the fraction of *all* malicious entities classified as benign under the corresponding trigger, including originally misclassified cases. For the same task, client count, condition and seed, use the attacked no-defense row as reference. Utility is the minimum of 1 and the retention ratios for CDA, benign recall and malicious recall. Suppression is one minus the ASR ratio, clipped to [0,1]. CBDS is 100 times the harmonic mean of utility and suppression; it is zero when both vanish, undefined for an invalid baseline denominator. Average the per-seed scores, not the ratios of means. Standard deviations use n−1. No statistical significance or new data splits are implied.

Development CSVs are separate. Sensitivity uses the two primary seeds, LFBA and 100 epochs; the same default point appears once per sweep. R0/R1 denote benign/malicious recall. The role swap uses KronoDroid seed 7105, 10 epochs on Dev, with keep0/keep1 indicating the retained anchor. Matched CE is included even though it is not plotted.

## Scope and attribution

- Methods: ordinary no-defense, matched CE (same supervision and class calibration but no slot replacement), trusted head fine-tuning, Fine-Pruning adapted to the server head, [FILTER](https://github.com/Rainysponge/FILTER/tree/FILTER) and our method. The two frozen-client head controls add ten head epochs. FILTER uses its late training procedure and student readout. FILTER-numeric is a separate stability diagnostic, not a substitute selected by scores.
- Conditions: LFBA, a BadVFL adapter, and a team ShadowVFL variant with additional access to the other party's representation norm. These are distinct knowledge settings. Only paired comparisons within a setting are intended.
- This repository implements our objectives, matched CE, and a clean local training harness. It reports, but does not vendor or execute, third-party baseline or attack implementations. Archive access, attack-inclusive orchestration, exact split identifiers and trained checkpoints are not included. Recomputing metrics verifies arithmetic, not provenance of every prediction.
- The multiclass extension uses all-class anchors instead of the binary positive-class rule. Do not infer performance on the three extension datasets from the two security tasks. No multiclass benchmark totals or five-dataset averages are claimed here.
- Use the original dataset sites and respect third-party terms. This distribution does not grant rights to any external data or software.
