# Data access and offline preparation

Use the original providers, follow their terms, and keep data outside the public tree. Do not visit collected URLs or execute sample files. Only fixed features are needed by the trainer. Data acquisition, extraction, and reconstruction of exact row ordering are not automated here.

| Task | First view | Second view | Ordinary | Trusted (benign / malicious) | Dev | Test |
|---|---|---|---:|---:|---:|---:|
| [TR-OP via KnowPhish](https://github.com/imethanlee/KnowPhish) | Screenshot, 512 | URL + HTML, 128 | 6,235 | 225 / 109 | 1,887 | 1,420 |
| [KronoDroid](https://github.com/aleguma/kronodroid) | Permissions, 173 | System calls, 289 | 46,686 | 167 / 167 | 15,488 | 15,621 |

### TR-OP

Work offline on aligned records. Group by the transitive closure of matching registrable domains, identical screenshot files or identical HTML files. Split by group (70% train pool, remainder divided between Dev and Test; seeds 5901, 5902). Take one representative per training group and sample by label (5903). The trusted count is 5% of the *initial* 6,683 entities rounded to 334. Exclude 114 other entities in selected groups. The two earlier 167-entity halves (5904) are both used for supervision. Neither is a validation set.

For RGB screenshots use the frozen ImageNet ResNet-18 (f37072fd), bilinear 224×224 resize, ImageNet normalization and identity final layer. For URL plus visible text (up to 20,000 characters of text), use unsigned unigram/bigram hashing (4096 bins, no normalization), TF-IDF and TruncatedSVD (128 components, seed 5905). Fit statistics and text transforms on ordinary rows only. Standardize views with ordinary means and population standard deviations, zeroing constant columns.

### KronoDroid

Use the real-device legitimate and malware tables. Exclude conflicting identifiers. Form components by matching nonempty package names or exact joint feature vectors. Use shuffled stratified group five-fold allocation (7101): fold 0 Test, 1 Dev, others training. Sample 167 per class from training without replacement (7102). Do not feed identifiers or detection metadata to the model. Apply log1p to the nonnegative features and standardize as above.

### Local interface

Install `python -m pip install -r requirements-data.txt` for the optional [split helpers](../preparation.py). After grouping, use one integer group ID per row, then assemble the two feature matrices in the same row order. Group IDs, ordering and library versions matter. Use local paths, not a data URL.

```python
from preparation import tr_op_groups, export_features
# Inputs supplied locally: groups, y, image_features, text_features.
splits = tr_op_groups(groups, y)  # or kronodroid_groups(groups, y)
# Fit feature transforms only on splits["ordinary"] before export.
export_features("data/tr_op", (image_features, text_features), y, splits)
```

The destination must be new. Only `ordinary.npz`, `trusted.npz` and `dev.npz` are exported. Each has arrays `id` (globally unique integer IDs across splits), `x0`, `x1` (finite floating matrices) and `y` (integer vector: 0 benign, 1 malicious). No pickled objects. The trainer expects the exact split sizes and dimensions above. Other corpora may differ; never pad or move Test rows to match. The local single-process harness simulates the parties. In a deployed protocol only the message tensors go to the server, not the raw views.

This is a preparation specification, not a claim that counts alone reconstruct the exact split. No private identifiers, individual labels, URLs, raw features, executable samples or pre-fitted objects are supplied.
