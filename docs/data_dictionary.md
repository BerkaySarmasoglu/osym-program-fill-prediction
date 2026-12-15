# Data dictionary: `data/processed/programs.csv`

One row per program and cohort year: 36,320 rows (all Table 4 rows of 2024, 2025 and 2026), 41 columns.
Rows outside the project scope are kept and marked in `exclusion_reason`; the notebook works with the 31,911 rows where it is empty.
The 2025 cohort trains the final model, 2026 is the test set and 2024 is used only in the extra-year experiment.
Built by `scripts/build_dataset.py`; read `program_code` as text (`dtype={"program_code": str}`).

**Known at prediction time** means: known when the preference guide is published, before candidates choose.
"Previous year" always means the cohort year minus one (for 2024 this is 2023, read only as history).
Missing counts refer to the 31,911 in-scope rows.

## Identifiers and raw columns

| Column | Type | Meaning | Source | Known at prediction time? |
| --- | --- | --- | --- | --- |
| `cohort` | int | Placement year of the row: 2024, 2025 or 2026 | Table 4 file | Yes |
| `program_code` | text | 9-digit ÖSYM program code. First digit: 1 state, 2 foundation, 3 KKTC, 4 abroad. ÖSYM reuses codes, so it is not a stable key across years | Table 4 | Yes (not a feature) |
| `university_type_raw` | text | DEVLET, VAKIF, KKTC, YURTDISI KAMU or YURTDISI VAKIF, as written by ÖSYM | Table 4 | Yes (used for the scope) |
| `university` | text | University name, with the city in parentheses when the name does not start with it | Table 4 | Yes (CV group, city lookup; not a feature) |
| `unit` | text | Faculty or school name; Title Case in 2024 and 2025, UPPER CASE in 2026 | Table 4 | Yes (source of `faculty_group`) |
| `program_name` | text | Program name with suffixes in parentheses, e.g. `Hukuk (İngilizce) (%50 İndirimli)` | Table 4 | Yes (source of several features) |
| `score_type` | text | SAY, EA, SÖZ or DİL | Table 4 | **Feature** |
| `quota` | int | General quota of the cohort year. The final value after corrections of the guide (grey area, see `docs/decisions.md`) | Table 4 | **Feature** |
| `school_first_quota` | float | School-first quota; empty if the program has none (14,870 rows) | Table 4 | Yes (cleaning checks only) |
| `exclusion_reason` | text | Empty for in-scope rows; otherwise the first rule that removes the row: `1` KKTC or foreign university, `2` open education, `3` quota for KKTC nationals, `4` campus located in KKTC. The code also knows `5` zero quota and `6` evening education (2023 only); neither occurs in these three cohorts | Derived from names and type | Yes |

## Outcomes of the cohort year (never features)

| Column | Type | Meaning | Source | Known at prediction time? |
| --- | --- | --- | --- | --- |
| `outcome_placed` | int | Candidates placed in the general quota. Can exceed `quota`, because empty school-first seats move into the general quota | Table 4 | **No**: builds the target, then removed |
| `outcome_min_score`, `outcome_max_score` | float | Lowest and highest placement score; empty when nobody was placed (550 rows) | Table 4 | **No**: an empty value reveals the target |
| `outcome_school_first_placed` | float | Placed in the school-first quota | Table 4 | **No** |
| `outcome_school_first_min_score`, `outcome_school_first_max_score` | float | Scores in the school-first quota | Table 4 | **No** |
| `is_underfilled` | int | **Target**: 1 if `outcome_placed` < `quota`, else 0 | Derived | No (target) |

## Attributes derived from names (group A and B)

| Column | Type | Meaning | Source | Known at prediction time? |
| --- | --- | --- | --- | --- |
| `field` | text | Department name without suffixes, in Turkish-aware lower case (364 values in scope) | `program_name` | **Feature** (30 most frequent kept, rest "infrequent") |
| `scholarship_type` | text | `full` (Burslu), `50`, `25` (İndirimli), `paid` (Ücretli) or `none` (state programs) | `program_name` | **Feature** |
| `language` | text | `English`, `other` (German, French, Arabic, ...) or `Turkish` | `program_name` | **Feature** |
| `is_mtok` | int | 1 if the program has the M.T.O.K. quota (vocational high-school graduates) | `program_name` | **Feature** |
| `is_uolp` | int | 1 for joint international programmes (UOLP) | `program_name` | **Feature** |
| `is_distance` | int | 1 for distance education (Uzaktan Öğretim) | `program_name` | **Feature** |
| `faculty_group` | text | One of 12 keyword groups of the faculty name, e.g. `health`, `engineering`, `economics_admin` | `unit` | **Feature** |
| `university_type` | text | `state` or `foundation` | `university_type_raw` | **Feature** |
| `city` | text | Province of the university's main campus, or of the campus named in the program name, e.g. `Tıp (Ankara)` | `data/external/university_mapping.csv` + `program_name` | Yes (not a feature: 81 values) |
| `region` | text | One of the 7 geographic regions of `city` | `city` | **Feature** |
| `is_metropolitan` | int | 1 for İstanbul, Ankara and İzmir | `city` | **Feature** |

## Matching to the previous year and change (group C)

| Column | Type | Meaning | Source | Known at prediction time? |
| --- | --- | --- | --- | --- |
| `match_type` | text | How the previous-year row was found: `code` (code, department and scholarship agree), `name` (unique name match) or `new` | Matching | Yes (not a feature) |
| `code_reused` | float | 1 if the code existed last year but belonged to another department or scholarship type | Matching | Yes (not a feature) |
| `is_new_program` | float | 1 if no previous-year row was found (`match_type` = `new`) | Matching | **Feature** |
| `quota_change` | float | `quota` minus the previous quota; empty for new programs (2,110 rows) | Previous year | **Feature** |
| `quota_change_pct` | float | `quota_change` / previous quota; empty for new programs | Previous year | **Feature** |
| `quota_trend` | text | `increased`, `decreased`, `same` or `new` | `quota_change` | **Feature** |

## Previous-year history (group D)

All empty for new programs (2,110 rows); missing values are filled with the training median inside the model pipeline.

| Column | Type | Meaning | Source | Known at prediction time? |
| --- | --- | --- | --- | --- |
| `fill_rate_prev` | float | Previous placed / previous quota, capped at 1 | Previous year | **Feature** |
| `was_underfilled_prev` | float | 1 if previous placed < previous quota (the persistence rule) | Previous year | **Feature** |
| `min_score_pct_prev` | float | Percentile of the previous minimum score within its score type; also empty when nobody was placed the year before (2,421 rows in total) | Previous year | **Feature** |
| `no_placement_prev` | float | 1 if nobody was placed the year before | Previous year | **Feature** |

## Competition (group E)

| Column | Type | Meaning | Source | Known at prediction time? |
| --- | --- | --- | --- | --- |
| `same_field_in_city` | float | Programs of the same department in the same city in the cohort year, the row itself included | Cohort-year catalogue (not outcomes) | **Feature** |
| `field_fill_rate_prev` | float | Seat-weighted fill rate of the department in the previous year; empty if the department did not exist (52 rows) | Previous year | **Feature** |
| `university_fill_rate_prev` | float | Seat-weighted fill rate of the university in the previous year; empty for a university without programs then (5 rows) | Previous year | **Feature** |

## Related files

| File | Content |
| --- | --- |
| `data/interim/table4_{year}.csv` | Parsed Table 4 per year (2023 to 2026): base columns plus quota, placed and scores of the general and school-first groups |
| `data/external/university_mapping.csv` | 202 universities with city and region; 2 cities set by hand (Gebze Teknik, Türk-Japon) |
| `data/raw/SOURCES.md` | Raw files, download URLs and checksums |
