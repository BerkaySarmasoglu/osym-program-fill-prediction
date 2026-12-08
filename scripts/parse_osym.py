"""Parse the official ÖSYM Table 4 workbooks into one tidy CSV per year.

Raw files are opened read-only. Columns are located by their header text because
the 2026 file no longer contains the earthquake-survivor quota group.
Run from anywhere: python3 scripts/parse_osym.py
"""
from pathlib import Path

import pandas as pd

DEMO = Path(__file__).resolve().parents[1]
RAW = DEMO / "data" / "raw"
INTERIM = DEMO / "data" / "interim"

RAW_PATTERNS = {2024: "tablo-4*.xlsx", 2025: "tablo4*.xlsx", 2026: "*tablo-4*.xlsx"}
BASE_COLUMNS = {
    "Program Kodu": "program_code",
    "Üniversite Türü": "university_type_raw",
    "Üniversite Adı": "university",
    "Fakülte/Yüksekokul Adı": "unit",
    "Program Adı": "program_name",
    "Puan Türü": "score_type",
}
GROUPS = {"Genel Kontenjan": "", "Okul Birincisi Kontenjanı": "school_first_"}
MEASURES = {"Kontenjan": "quota", "Yerleşen": "placed",
            "En Küçük Puan": "min_score", "En Büyük Puan": "max_score"}
EMPTY_MARKER = "--"

# Official Table 1 (lisans): state quota, state placed, foundation quota, foundation placed.
TABLE1 = {
    2024: (320448, 312996, 100003, 86629),
    2025: (280900, 277878, 107764, 80633),
    2026: (265356, 263101, 99638, 77827),
}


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
    expected = len(BASE_COLUMNS) + len(GROUPS) * len(MEASURES)
    if len(position) != expected:
        raise ValueError(f"{year}: found {len(position)} of {expected} expected columns")

    df = raw.iloc[3:, list(position.values())].copy()
    df.columns = list(position)
    for col in df.columns[len(BASE_COLUMNS):]:
        # errors="raise": an unexpected marker must stop the pipeline, not become NaN.
        df[col] = pd.to_numeric(df[col].replace(EMPTY_MARKER, None), errors="raise")
    for col in BASE_COLUMNS.values():
        df[col] = df[col].str.replace(r"\s+", " ", regex=True).str.strip()
    df.insert(0, "year", year)
    return df.reset_index(drop=True)


def table1_totals(df: pd.DataFrame) -> tuple[int, ...]:
    """Recompute the four Table 1 totals (general + school-first quotas)."""
    name = df["program_name"].map(tr_lower)
    keep = ~name.str.contains("(açıköğretim)", regex=False) & ~name.str.contains("kktc uyruklu")
    out = []
    for kind in ("DEVLET", "VAKIF"):
        part = df[keep & df["university_type_raw"].eq(kind)]
        for measure in ("quota", "placed"):
            out.append(int(part[measure].sum() + part[f"school_first_{measure}"].sum()))
    return tuple(out)


def main() -> None:
    INTERIM.mkdir(parents=True, exist_ok=True)
    for year in RAW_PATTERNS:
        df = parse_year(year)
        totals = table1_totals(df)
        if totals != TABLE1[year]:
            raise ValueError(f"{year}: Table 1 mismatch, parsed {totals}, official {TABLE1[year]}")
        df.to_csv(INTERIM / f"table4_{year}.csv", index=False)
        print(f"{year}: {len(df):,} rows, all four Table 1 totals match {totals}")


if __name__ == "__main__":
    main()
