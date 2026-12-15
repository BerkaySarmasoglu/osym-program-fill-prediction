# Decision log

Dated record of the project decisions, newest last. Each entry states what was decided, why, and where the evidence is.
Dates are the day a decision entered the repository. Most of the 8 December decisions were first tried in a working demo on 3 December.

## 1 December 2026: data source

- **Decision:** use the official ÖSYM placement tables (Table 4, lisans) as the only data source. Raw files stay out of git.
- **Why:** public, official and complete for every program; collecting and labelling it ourselves is part of the task.
- **Note:** the tables are published as XLSX, not PDF as first planned, so the parser reads Excel and needs no PDF library.
- **Evidence:** `data/raw/SOURCES.md` (URLs, download dates, SHA-256).

## 8 December 2026

### Evaluation design B (temporal)
- **Decision:** train and cross-validate on the 2025 cohort (lag features from 2024); test once on the whole 2026 cohort (lag features from 2025).
- **Why:** it is the situation of real use (learn from last year, predict this year). The gate condition was met: all Table 1 totals
  of every parsed year match the official numbers exactly.
- **Evidence:** notebook step 3.1; `scripts/parse_osym.py` stops on any difference.

### Target
- **Decision:** `is_underfilled` = 1 if placed < **general** quota in the central placement.
- **Why:** empty school-first seats are moved into the general quota, so placed > quota is normal (3,114 programs in 2025, every case
  explained by empty school-first seats). An underfilled general quota therefore means that demand was really missing.

### Scope
- **Decision:** keep state and foundation universities. Remove KKTC and foreign universities, open education, KKTC-national quotas,
  campuses of state universities located in KKTC (METU, ITU, ASBU) and rows with quota 0. Keep distance education with a flag.
- **Why:** the removed groups follow other rules or compete in another market; the KKTC campuses are registered under Ankara or İstanbul,
  so they would distort the city features. ÖSYM counts distance education as formal education in Table 1.
- **Evidence:** cleaning funnel in notebook step 3.3 (2025: 12,265 rows → 10,827 programs).

### Matching programs across years
- **Decision:** a program matches its previous year by code only if the department and the scholarship type also agree; the rest
  is matched by university + department + suffixes when that name is unique on both sides. Everything else is a new program.
- **Why:** ÖSYM reuses codes for other departments (12 cases in 2025, 10 in 2024). A program whose scholarship type changed is treated
  as new on purpose: the price changed, so last year's fill rate no longer describes it.
- **Evidence:** notebook step 3.4; `scripts/test_pipeline.py::test_matching`.

### Features
- **Decision:** 23 features in five groups (program, university, change, own history, competition), all known when the preference
  guide is published. No `is_evening` feature. The final quota is kept although it comes from the result table (grey area).
- **Why:** no evening program exists in 2024 to 2026. Removing every quota feature costs only about 0.005 F1, so the grey area
  does not carry the result.
- **Evidence:** notebook steps 4 and 5; robustness table in step 8.

### Cross-validation and model selection
- **Decision:** 5-fold `StratifiedGroupKFold`, group = university + department, one shared fold list for every model.
  Models are compared on accuracy, F1 and ROC AUC; **the final model is chosen by CV F1**. `class_weight="balanced"`, no SMOTE,
  threshold 0.5. Reference: the persistence rule "this year = last year".
- **Why:** scholarship variants of one department are near copies and must not sit in training and validation at the same time.
  Most features are categorical, so synthetic records make little sense. A fixed threshold keeps the comparison fair.
- **Evidence:** notebook steps 7 and 8. Plain folds give almost the same F1 (0.822 against 0.825).

### Apriori implemented by us
- **Decision:** our own level-wise Apriori with the target on the right-hand side; no `mlxtend`.
- **Why:** not installed and not needed; our version is checked against a brute-force search on all two-item rules.
- **Evidence:** notebook step 9.

### Environment and pipeline
- **Decision:** pin all package versions in `requirements.txt` (Python 3.12, pandas 3.1.2, scikit-learn 1.9.1). The notebook runs the
  scripts itself (`REBUILD_FROM_RAW`), and the interim and processed CSV files are committed.
- **Why:** scikit-learn 1.5 and 1.9 build different folds and forests from the same code and seed (2026 test F1 0.803 against 0.775),
  so results are only comparable within one environment. The committed CSV files let the notebook run without the raw files.

## 11 December 2026: K-means as description only

- **Decision:** K-means (bonus) on seven continuous, scaled attributes of the programs with a history, k = 3. It describes the programs
  and is not a feature of the classifiers.
- **Why:** at k = 3 the silhouette of the real data is furthest above that of column-shuffled data (0.33 against 0.18; at most
  0.07 apart for any other k), and the SSE curve bends there. Adding the clusters as a feature would add complexity without a clear gain.
- **Evidence:** notebook section 9.2.

## 14 December 2026: 2023 data as history

- **Decision:** add the 2023 Table 4, used only as the previous year of the 2024 cohort. Evening programs (İÖ, 561 rows, only in 2023)
  are removed from that history.
- **Why:** to test whether a second training year (2024) helps. Evening programs no longer exist and would distort the 2024 department
  and university fill rates.
- **Note:** the 2023 Table 1 counts every quota group and the KKTC-national quotas, so the parser checks 2023 against that wider scope.

## 15 December 2026: final model trained on 2025 only

- **Decision:** the 2024 cohort does **not** enter the final training data. It stays in the notebook as an experiment and in the
  hypothesis table.
- **Why:** the rule fixed before the check was "keep 2024 only if it improves the cross-validated F1". It does not: on the same 2025
  validation rows the forest reaches F1 0.816 with 2024 against 0.824 without it (tree 0.758 against 0.769). The two-year model had
  also been run on the 2026 test (F1 0.766 against 0.775), so the test has been seen twice; the notebook says so in step 6.
- **Evidence:** notebook step 8, "Does the 2024 cohort help?".
- **Related finding:** 37% of the 2024 programs had an increased quota (15% in 2025, 10% in 2026), most often by exactly 5 seats.
  This explains why H2 fails in 2024 and is noted in step 10.

## Extra models and checks that do not change the final model

- **kNN** (StandardScaler, Manhattan, k = 5, chosen by CV) was added after the first test run to show the scaling and distance
  decisions. It is reported on cross-validation only and is not a candidate for the final model.
