# Will a Turkish undergraduate program fill its quota?

Data Mining term project, Ege University, Computer Engineering, 2026.

We predict whether an undergraduate (lisans) program stays underfilled in the central YKS placement, using only information that is
known when the preference guide is published. The data is collected by us from the official ÖSYM placement tables of 2023 to 2026.
The whole analysis, with every decision and its reason, is in **`project.ipynb`**.

## Result in short

| | Accuracy | F1 (underfilled) | ROC AUC |
| --- | --- | --- | --- |
| Random forest, 5-fold CV on 2025 | 0.935 | 0.825 | 0.981 |
| Random forest, test on 2026 | 0.924 | 0.775 | 0.979 |
| Rule "this year = last year", test on 2026 | 0.940 | 0.783 | 0.869 |

The model ranks programs by risk much better than the simple rule, and it is the only one that says anything about new programs.
On F1 neither side wins (difference -0.007, 95% interval [-0.036, +0.023]). Who pays (scholarship type) and last year's status explain most of it.

## How to run

Python 3.12. From the repository root:

```
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Open `project.ipynb` with the `.venv` kernel and run all cells (about a minute and a half). The versions in `requirements.txt` are pinned
on purpose: another scikit-learn version gives different folds and slightly different numbers.

- The notebook starts with `REBUILD_FROM_RAW = False`: it reads the committed CSV files and runs without the raw files.
- To rebuild everything from the raw files, put them in `data/raw/{year}/` (see `data/raw/SOURCES.md` for URLs and checksums)
  and set `REBUILD_FROM_RAW = True` in the first code cell.
- Slides: `jupyter nbconvert --to slides --no-input project.ipynb`.
- Pipeline tests alone: `.venv/bin/python scripts/test_pipeline.py`.

## Repository

```
project.ipynb                         the analysis (the only deliverable)
requirements.txt                      pinned package versions
scripts/parse_osym.py                 raw Table 4 workbooks -> data/interim, checked against the official Table 1
scripts/make_university_mapping.py    university -> city and region
scripts/build_dataset.py              interim tables -> data/processed/programs.csv (features, previous-year matching)
scripts/test_pipeline.py              checks for the three scripts above
data/raw/SOURCES.md                   where the raw files come from (the files themselves are not committed)
data/interim/table4_{year}.csv        parsed tables, 2023 to 2026
data/external/university_mapping.csv  202 universities with city and region
data/processed/programs.csv           the dataset read by the analysis
docs/data_dictionary.md               every column: meaning, type, source, known at prediction time
docs/decisions.md                     dated log of the project decisions
```

## Design in one paragraph

Train and cross-validate on the 2025 programs (history from 2024), test once on all 2026 programs (history from 2025).
Cross-validation uses 5 grouped folds (university + department), and the final model is chosen by F1. Four classifiers are compared
on the same folds (most-frequent baseline, categorical Naive Bayes, decision tree, random forest), with kNN as an extra, Apriori
rules and K-means clusters as bonus methods, and three hypotheses written before modelling. A second training year (2024) was
tested and rejected because it did not improve cross-validated F1. Details and reasons: `docs/decisions.md`.
