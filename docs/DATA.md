# Data access and offline preparation

Use the original providers, follow their terms, and keep data outside the public tree. Do not visit collected URLs or execute sample files. Only fixed features are needed by the trainer. Data acquisition, extraction, and reconstruction of exact row ordering are not automated here.

| Task | First view | Second view | Ordinary | Trusted (benign / malicious) | Dev | Test |
|---|---|---|---:|---:|---:|---:|
| [TR-OP via KnowPhish](https://github.com/imethanlee/KnowPhish) | Screenshot, 512 | URL + HTML, 128 | 6,235 | 225 / 109 | 1,887 | 1,420 |
| [KronoDroid](https://github.com/aleguma/kronodroid) | Permissions, 173 | System calls, 289 | 46,686 | 167 / 167 | 15,488 | 15,621 |

### Accounting for all rows

The counts below refer to the release used for the study. A matching row count is necessary but does not prove identical entity membership.

| Dataset | Source records | Exclusions before grouping | Held out of all four splits | Ordinary + trusted + Dev + Test |
|---|---:|---:|---:|---:|
| TR-OP | 10,000 | 10 missing input URLs | 114 other members of trusted groups | 6,235 + 334 + 1,887 + 1,420 = 9,876 |
| KronoDroid | 78,137 | 8 rows with conflicting labels | 0 | 46,686 + 334 + 15,488 + 15,621 = 78,129 |

### TR-OP

Use the [TR-OP release linked by KnowPhish](https://github.com/imethanlee/KnowPhish). Work offline. Sort entity directories by their archive paths; align the screenshot, HTML and input URL from the same directory. Ten records lacked `input_url.txt`, leaving 9,990 eligible rows. Treat pages from Tranco as benign and those from OpenPhish as phishing.

Form connected components by matching registrable domains (including private suffixes), identical screenshot bytes or identical nonempty HTML bytes. Use the offline public suffix list, falling back to the host if there is no registrable domain. The study obtained 7,334 groups. Preserve group numbering as well as row order when applying the split helper.

The first group split assigns 70% of **groups**, not necessarily 70% of rows, to the training pool (seed 5901). A second group split divides the remainder between Dev and Test (5902). The training pool contained 6,683 rows. Select one candidate per training group and stratify the selection of 334 trusted entities by label (5903). The budget is 5% of the initial pool, rounded to the nearest integer. Exclude the other 114 rows from selected groups: 6,683 − 334 − 114 = 6,235 ordinary rows. Both 167-entity halves (5904) are used for supervision, not validation.

For RGB screenshots use the frozen ImageNet ResNet-18 (f37072fd), bilinear 224×224 resize, ImageNet normalization and identity final layer. For URL plus visible text (up to 20,000 characters of text), use unsigned unigram/bigram hashing (4096 bins, no normalization), TF-IDF and TruncatedSVD (128 components, seed 5905). Fit statistics and text transforms on ordinary rows only. Standardize views with ordinary means and population standard deviations, zeroing constant columns.

For text extraction, exclude `script`, `style`, `noscript` and `template` elements, collapse whitespace and prepend the URL to the extracted text. This approximates visible text without executing page content.

### KronoDroid

Use the [real-device release](https://github.com/aleguma/kronodroid) in the original within-file order, with the 36,755 legitimate rows followed by the 41,382 malware rows. Four APK SHA-256 identifiers occurred under both labels. Exclude both rows for each such identifier (eight rows total), leaving 78,129 unique applications.

The static view spans `ACCEPT_HANDOVER` through `total_perm` (173 fields) and the dynamic view spans `execve` through `nr_syscalls` (289 fields), inclusive. Exclude identifiers, labels and detection metadata from the input. Group by identical joint feature vectors or matching package names after trimming whitespace. Ignore empty package names and the placeholders `none`, `nan`, `unknown` and `null` (case-insensitive) when making package-based links.

Use shuffled stratified group five-fold allocation (7101): fold 0 is Test, fold 1 is Dev, and the other folds are the training pool. Select 167 training entities per class without replacement (7102). Apply log1p to the nonnegative features and standardize as above. Ordinary and trusted entities are distinct; the group isolation across train, Dev and Test does not imply that these two training subsets have disjoint groups.

### Local interface

The helpers start with **already aligned and grouped** rows. They do not acquire the raw datasets, construct connected components or extract the views. The optional requirements cover the split helpers only; they are not a complete feature-extraction environment.

Install `python -m pip install -r requirements-data.txt` for the optional [split helpers](../preparation.py). After grouping, use one integer group ID per row, then assemble the two feature matrices in the same row order. Group IDs, ordering and library versions matter. Use local paths, not a data URL.

```python
from preparation import tr_op_groups, kronodroid_groups, export_features

# Supply aligned integer group IDs and binary labels for ONE dataset.
splits = tr_op_groups(groups, y)  # TR-OP
# For KronoDroid use: splits = kronodroid_groups(groups, y)

# Supply two feature matrices in the same row order.
# Fit all data-dependent transforms on splits["ordinary"] only.
export_features("data/tr_op", (image_features, text_features), y, splits)
# For KronoDroid use instead:
# export_features("data/kronodroid", (permissions, system_calls), y, splits)
```

The destination must be new. Only `ordinary.npz`, `trusted.npz` and `dev.npz` are exported. Each has arrays `id` (globally unique integer IDs across splits), `x0`, `x1` (finite floating matrices) and `y` (integer vector: 0 benign, 1 malicious). No pickled objects. The trainer expects the exact split sizes and dimensions above. Other corpora may differ; never pad or move Test rows to match. The local single-process harness simulates the parties. In a deployed protocol only the message tensors go to the server, not the raw views.

This is a preparation specification, not a claim that counts alone reconstruct the exact split. No private identifiers, individual labels, URLs, raw features, executable samples or pre-fitted objects are supplied.
