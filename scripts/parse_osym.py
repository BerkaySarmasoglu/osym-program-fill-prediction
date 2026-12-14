"""Parse the official ÖSYM Table 4 workbooks into one tidy CSV per year.

Raw files are opened read-only. Columns are located by their header text because
the 2026 file no longer contains the earthquake-survivor quota group, and the 2023 file
names the groups differently ("Genel Yerleştirme" instead of "Genel Kontenjan").
Run from anywhere: python3 scripts/parse_osym.py
"""
from pathlib import Path

import pandas as pd

DEMO = Path(__file__).resolve().parents[1]
RAW = DEMO / "data" / "raw"
INTERIM = DEMO / "data" / "interim"

RAW_PATTERNS = {2023: "tablo4*.xlsx", 2024: "tablo-4*.xlsx", 2025: "tablo4*.xlsx", 2026: "*tablo-4*.xlsx"}
BASE_COLUMNS = {
    "Program Kodu": "program_code",
    "Üniversite Türü": "university_type_raw",
    "Üniversites Türü": "university_type_raw",  # typo in the 2023 header
    "Üniversite Adı": "university",
    "Fakülte/Yüksekokul Adı": "unit",
    "Program Adı": "program_name",
    "Puan Türü": "score_type",
}
GROUPS = {"Genel Kontenjan": "", "Okul Birincisi Kontenjanı": "school_first_",
          "Genel Yerleştirme": "", "Okul Birincisi Yerleştirme": "school_first_"}  # 2023 names
MEASURES = {"Kontenjan": "quota", "Yerleşen": "placed",
            "En Küçük Puan": "min_score", "En Büyük Puan": "max_score"}
EMPTY_MARKER = "--"
BASE_NAMES = list(dict.fromkeys(BASE_COLUMNS.values()))  # 6 names; two headers map to one name

# Official Table 1 (lisans): state quota, state placed, foundation quota, foundation placed.
TABLE1 = {
    2023: (386323, 378147, 102518, 92937),
    2024: (320448, 312996, 100003, 86629),
    2025: (280900, 277878, 107764, 80633),
    2026: (265356, 263101, 99638, 77827),
}


# In 2023 Table 1 counts every quota group (also earthquake survivors, women over 34, relatives of
# martyrs and veterans) and the KKTC-national quotas; only open education is left out. From 2024 on it
# counts the general and school-first quotas without KKTC-national quotas. The 2023 check therefore
# needs the raw sheet, because the parsed table keeps only the general and school-first groups.
TABLE1_ALL_GROUPS = {2023}


def tr_lower(text: str) -> str:
    """Lowercase with Turkish dotted and dotless i handled correctly."""
    return text.replace("İ", "i").replace("I", "ı").lower()


def raw_file(year: int) -> Path:
    """Return the single Table 4 workbook of a year."""
    matches = list((RAW / str(year)).glob(RAW_PATTERNS[year]))
    if len(matches) != 1:
        raise FileNotFoundError(f"expected one Table 4 file for {year}, found {matches}")
    return matches[0]


def read_raw(year: int) -> pd.DataFrame:
    """Read a workbook as text, without any header handling (read-only)."""
    raw = pd.read_excel(raw_file(year), header=None, dtype=str)
    if str(year) not in raw.iat[0, 0] or "TABLO-4" not in raw.iat[0, 0]:
        raise ValueError(f"unexpected title for {year}: {raw.iat[0, 0]}")
    return raw


def parse_year(year: int, raw: pd.DataFrame | None = None) -> pd.DataFrame:
    """Turn one raw Table 4 sheet into the general and school-first columns."""
    if raw is None:
        raw = read_raw(year)
    groups, headers = raw.iloc[1].ffill(), raw.iloc[2]
    position = {}
    for i, (group, header) in enumerate(zip(groups, headers)):
        if header in BASE_COLUMNS:
            position[BASE_COLUMNS[header]] = i
        elif group in GROUPS:
            position[GROUPS[group] + MEASURES[header]] = i
    expected = len(BASE_NAMES) + len(set(GROUPS.values())) * len(MEASURES)
    if len(position) != expected:
        raise ValueError(f"{year}: found {len(position)} of {expected} expected columns")

    df = raw.iloc[3:, list(position.values())].copy()
    df.columns = list(position)
    for col in df.columns[len(BASE_NAMES):]:
        # errors="raise": an unexpected marker must stop the pipeline, not become NaN.
        df[col] = pd.to_numeric(df[col].replace(EMPTY_MARKER, None), errors="raise")
    for col in BASE_NAMES:
        df[col] = df[col].str.replace(r"\s+", " ", regex=True).str.strip()
    df.insert(0, "year", year)
    return df.reset_index(drop=True)


def all_group_totals(raw: pd.DataFrame) -> pd.DataFrame:
    """Quota and placed summed over every quota group of the raw sheet, one row per program."""
    headers = raw.iloc[2]
    body = raw.iloc[3:].replace(EMPTY_MARKER, None).reset_index(drop=True)
    out = {}
    for measure, header in (("quota", "Kontenjan"), ("placed", "Yerleşen")):
        columns = [i for i, h in enumerate(headers) if h == header]
        out[f"all_{measure}"] = body.iloc[:, columns].apply(pd.to_numeric, errors="raise").sum(axis=1)
    return pd.DataFrame(out)


def table1_totals(df: pd.DataFrame, raw: pd.DataFrame | None = None) -> tuple[int, ...]:
    """Recompute the four Table 1 totals.

    Without `raw`: general + school-first quotas, without open education and KKTC-national quotas (2024 on).
    With `raw`: every quota group of the raw sheet, without open education only (the 2023 scope).
    """
    name = df["program_name"].map(tr_lower)
    keep = ~name.str.contains("(açıköğretim)", regex=False)
    if raw is None:
        keep &= ~name.str.contains("kktc uyruklu")
        measures = {m: df[m].fillna(0) + df[f"school_first_{m}"].fillna(0) for m in ("quota", "placed")}
    else:
        totals = all_group_totals(raw).set_axis(df.index)
        measures = {m: totals[f"all_{m}"] for m in ("quota", "placed")}
    out = []
    for kind in ("DEVLET", "VAKIF"):
        part = keep & df["university_type_raw"].eq(kind)
        for measure in ("quota", "placed"):
            out.append(int(measures[measure][part].sum()))
    return tuple(out)


def check_table1(year: int, df: pd.DataFrame, raw: pd.DataFrame | None = None) -> tuple[int, ...]:
    """Stop if the parsed table does not reproduce the official Table 1 of its year."""
    if year in TABLE1_ALL_GROUPS:
        raw = read_raw(year) if raw is None else raw
        totals = table1_totals(df, raw)
    else:
        totals = table1_totals(df)
    if totals != TABLE1[year]:
        raise ValueError(f"{year}: Table 1 mismatch, parsed {totals}, official {TABLE1[year]}")
    return totals


def main() -> None:
    INTERIM.mkdir(parents=True, exist_ok=True)
    for year in RAW_PATTERNS:
        raw = read_raw(year)
        df = parse_year(year, raw)
        totals = check_table1(year, df, raw)
        df.to_csv(INTERIM / f"table4_{year}.csv", index=False, lineterminator="\n")
        print(f"{year}: {len(df):,} rows, all four Table 1 totals match {totals}")


if __name__ == "__main__":
    main()
