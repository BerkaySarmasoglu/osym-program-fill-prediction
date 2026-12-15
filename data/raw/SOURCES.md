# Raw data sources

The raw files are not committed (see `.gitignore`). This file records where each file came from and its SHA-256 checksum,
so that anyone can download the same files and check that they are byte-identical.

- Publisher: ÖSYM (Ölçme, Seçme ve Yerleştirme Merkezi), YKS placement results, published statistics.
- 2024 to 2026: downloaded by hand on **1 December 2026** between 21:11 and 21:13 Turkish time (18:11 to 18:13 UTC).
- 2023: downloaded by hand on **15 December 2026** at 21:04 Turkish time (18:04 UTC), added later as history for the 2024 cohort.
- URLs and times were taken from the download metadata that macOS stores with each file.
- Place each file into `data/raw/{year}/` without renaming it. `scripts/parse_osym.py` finds the Table 4 files by name pattern.

## Files

| Year | File | Content | Used by the pipeline | Size (bytes) |
| --- | --- | --- | --- | --- |
| 2023 | `tablo4yd_22082023.xlsx` | Table 4 | Yes: lag features of the 2024 cohort (history only) | 1,761,991 |
| 2023 | `tablo3yd_22082023.xlsx` | Table 3 | No, out of scope | 1,489,738 |
| 2023 | `sayisalbilgileryd21082023.pdf` | Sayısal Bilgiler, Table 1 | Validation only | 189,809 |
| 2024 | `tablo-4minmax_b27082024.xlsx` | Table 4: undergraduate (lisans) programs, quota, placed, min/max score | Yes: lag features of the 2025 cohort; the 2024 cohort itself only in the extra-year experiment | 1,774,134 |
| 2024 | `tablo-3minmax_d27082024.xlsx` | Table 3: associate degree (ön lisans) programs | No, out of scope | 1,453,124 |
| 2024 | `sayisalbilgiler_sd27082024.pdf` | Sayısal Bilgiler, Table 1: state and foundation totals | Validation only (totals are constants in `parse_osym.py`) | 265,705 |
| 2025 | `tablo4_ykd25082025.xlsx` | Table 4 | Yes: training cohort, lag features of the 2026 cohort | 1,827,026 |
| 2025 | `tablo3_ykd25082025.xlsx` | Table 3 | No, out of scope | 1,426,602 |
| 2025 | `sayisalbilgiler_ykd25082025.pdf` | Sayısal Bilgiler, Table 1 | Validation only | 216,015 |
| 2026 | `en-kucuk-ve-en-buyuk-puanlar-tablo-4-rps0lq-18092428.xlsx` | Table 4 | Yes: test cohort | 1,579,470 |
| 2026 | `en-kucuk-ve-en-buyuk-puanlar-tablo-3-0wptq7-18092428.xlsx` | Table 3 | No, out of scope | 1,207,278 |
| 2026 | `2026-yks-yerlestirme-sonuclarina-liskin-sayisal-bilgiler-bxo4wg-18092428.pdf` | Sayısal Bilgiler, Table 1 | Validation only | 279,499 |

## Download URLs

```
https://dokuman.osym.gov.tr/pdfdokuman/2023/YKS/YERLESTIRME/tablo4yd_22082023.xlsx
https://dokuman.osym.gov.tr/pdfdokuman/2023/YKS/YERLESTIRME/tablo3yd_22082023.xlsx
https://dokuman.osym.gov.tr/pdfdokuman/2023/YKS/YERLESTIRME/sayisalbilgileryd21082023.pdf
https://dokuman.osym.gov.tr/pdfdokuman/2024/YKS/YERLESTIRME/tablo-4minmax_b27082024.xlsx
https://dokuman.osym.gov.tr/pdfdokuman/2024/YKS/YERLESTIRME/tablo-3minmax_d27082024.xlsx
https://dokuman.osym.gov.tr/pdfdokuman/2024/YKS/YERLESTIRME/sayisalbilgiler_sd27082024.pdf
https://dokuman.osym.gov.tr/pdfdokuman/2025/YKS/YERLESTI%CC%87RME/tablo4_ykd25082025.xlsx
https://dokuman.osym.gov.tr/pdfdokuman/2025/YKS/YERLESTI%CC%87RME/tablo3_ykd25082025.xlsx
https://dokuman.osym.gov.tr/pdfdokuman/2025/YKS/YERLESTI%CC%87RME/sayisalbilgiler_ykd25082025.pdf
https://cdn.osym.gov.tr/en-kucuk-ve-en-buyuk-puanlar-tablo-4-rps0lq-18092428.xlsx
https://cdn.osym.gov.tr/en-kucuk-ve-en-buyuk-puanlar-tablo-3-0wptq7-18092428.xlsx
https://cdn.osym.gov.tr/2026-yks-yerlestirme-sonuclarina-liskin-sayisal-bilgiler-bxo4wg-18092428.pdf
```

Note: in the 2025 folder name ÖSYM writes "YERLESTİRME" as a plain `I` followed by a combining dot (U+0307),
shown above in percent-encoded form (`I%CC%87`). Typing a normal `İ` or `I` may not find the file.

## SHA-256 checksums

```
624a889eb3a8812d44ec5c42e1c8175c58790fa9647730c53478910e276daf05  2023/tablo4yd_22082023.xlsx
c10560400ef8a9191b142f5ac9c56bba2b58fef1ade2e8c4dd42a11695e72775  2023/tablo3yd_22082023.xlsx
f2e0960d32916a5c22fd230bbacd2db7cab66ef836adf476fe4a9ac861b18db7  2023/sayisalbilgileryd21082023.pdf
78888c5e63ade3e7ceedb6be765574979a66bbed1ef4878a5fa3237cdc55044f  2024/tablo-4minmax_b27082024.xlsx
377aa1b89bbb0f1b787c47b94c960456db854d2e3e09994647b6b614d9764d3e  2024/tablo-3minmax_d27082024.xlsx
f608de0caeaabc8f6b94223baf31409b903718e2f11333d45420fb6f63452bc2  2024/sayisalbilgiler_sd27082024.pdf
8def915efd6bbce1f74274bb41e750718f17fa90de337d320fa072153a14c055  2025/tablo4_ykd25082025.xlsx
07031579f7a732f9049b9e7c97dc52a980dede404ce1f378339e9d0e51085534  2025/tablo3_ykd25082025.xlsx
f62ac0ce710155f6fb13f769359afdd150200b0599d9c1c60daa8505fc73d107  2025/sayisalbilgiler_ykd25082025.pdf
a22173410c03ed51d3f79491b416ad177a082754248378aa5188e85d68586e40  2026/en-kucuk-ve-en-buyuk-puanlar-tablo-4-rps0lq-18092428.xlsx
35d2b182b59415567f26f824405a010b8d28f173d82427e5939485920052dad0  2026/en-kucuk-ve-en-buyuk-puanlar-tablo-3-0wptq7-18092428.xlsx
906d293276312ef9ebe7e32fb4a03a0b08944f43de81c09865413cb059cbaa1f  2026/2026-yks-yerlestirme-sonuclarina-liskin-sayisal-bilgiler-bxo4wg-18092428.pdf
```

Check from the repository root (no output means all files match):

```
cd data/raw && shasum -a 256 -c --quiet SOURCES.md 2>/dev/null; cd ../..
```

`shasum -c` reads only the checksum lines above and ignores the rest of this file.

## Validation against the official Table 1

Scope used by ÖSYM in Table 1: state and foundation universities, without open education (açıköğretim) and
KKTC-national quotas, general plus school-first quotas. The parser recomputes these four totals for every year
and stops if one of them differs. All 16 match exactly.

**2023 is different.** The 2023 Table 1 counts every quota group (general, school-first, earthquake survivors,
women over 34, relatives of martyrs and veterans) and also the KKTC-national quotas; only open education is left out.
The parser therefore checks 2023 against sums over all quota groups of the raw sheet (`TABLE1_ALL_GROUPS`).

| Year | State quota | State placed | Foundation quota | Foundation placed |
| --- | --- | --- | --- | --- |
| 2023 | 386,323 | 378,147 | 102,518 | 92,937 |
| 2024 | 320,448 | 312,996 | 100,003 | 86,629 |
| 2025 | 280,900 | 277,878 | 107,764 | 80,633 |
| 2026 | 265,356 | 263,101 | 99,638 | 77,827 |

## Frozen dataset

`data/processed/programs.csv`, built by `scripts/build_dataset.py` from the Table 4 files above.

| Item | Value |
| --- | --- |
| Rows / columns | 36,320 / 41 (all Table 4 rows of 2024, 2025 and 2026; out-of-scope rows kept with `exclusion_reason`) |
| 2024 cohort (experiment only, not in the final training data) | 11,816 rows, of which 10,368 in scope; 1,312 underfilled (12.7%); history from 2023 |
| 2025 cohort (training) | 12,265 rows, of which 10,827 in scope; 1,789 underfilled (16.5%) |
| 2026 cohort (test) | 12,239 rows, of which 10,716 in scope; 1,494 underfilled (13.9%) |
| SHA-256 | `2350e111faf172f8e6792511ee89a5da698b1a7bc47741e2d600ae0012f90cba` |
| 2025 and 2026 rows | identical to the earlier two-cohort file (checked with `pandas.testing.assert_frame_equal`) |
| Built with | Python 3.12, pandas 3.1.2 (`requirements.txt`); pandas 2.2.2 gives the same bytes |
