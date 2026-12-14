"""Build data/processed/programs.csv: one row per program in the 2024, 2025 and 2026 cohorts.

2023 is read only as the history (lag features) of the 2024 cohort.

Out-of-scope rows are kept with an `exclusion_reason` so that the notebook can show
the cleaning funnel. Outcome columns of the cohort year carry the prefix `outcome_`.
Lag features use the previous year only. Nothing here is fitted on target values.
"""
import re

import numpy as np
import pandas as pd

from make_university_mapping import REGION_OF
from parse_osym import DEMO, INTERIM, tr_lower

COHORTS = (2024, 2025, 2026)
HISTORY_ONLY = 2023
SUFFIX = re.compile(r"\(([^()]*)\)")  # "Hukuk (İngilizce) (Burslu)" -> "İngilizce", "Burslu"
OTHER_LANGUAGES = {"almanca", "fransızca", "arapça", "rusça", "ispanyolca", "italyanca", "çince",
                   "japonca", "korece", "farsça", "ermenice", "bulgarca", "boşnakça", "yunanca",
                   "lehçe", "ukraynaca", "azerbaycan türkçesi", "gürcüce", "kürtçe", "zazaca", "süryanice"}
SCHOLARSHIPS = {"burslu": "full", "%50 indirimli": "50", "%25 indirimli": "25", "ücretli": "paid"}

# The first matching keyword decides, so the order matters.
FACULTY_KEYWORDS = [
    ("health", ("sağlık", "tıp", "diş hekim", "eczacılık", "hemşirelik", "veteriner")),
    ("law", ("hukuk",)),
    ("education", ("eğitim fak", "eğitim bilimleri")),
    ("theology", ("ilahiyat", "islami", "dini ilimler")),
    ("engineering", ("mühendislik", "teknoloji fak", "bilgisayar", "bilişim", "elektrik", "makine",
                     "inşaat", "kimya", "maden", "uçak", "gemi inşaatı", "teknoloji")),
    ("economics_admin", ("iktisa", "işletme", "siyasal", "yönetim", "ticari", "ticaret", "finans", "ekonomi")),
    ("communication", ("iletişim",)),
    ("arts_architecture", ("sanat", "mimarlık", "tasarım", "konservatuvar")),
    ("agriculture", ("ziraat", "orman", "su ürünleri", "tarım", "su bilimleri", "hayvansal")),
    ("applied", ("uygulamalı", "yüksekokul", "turizm", "spor", "havacılık", "denizcilik")),
    ("science_letters", ("fen", "edebiyat", "insan", "dil ", "diller", "sosyal", "beşeri")),
]


def faculty_group(unit: str) -> str:
    """Map a faculty or school name to a broad group."""
    text = tr_lower(unit)
    if "açık ve uzaktan" in text:
        return "other"
    return next((g for g, words in FACULTY_KEYWORDS if any(w in text for w in words)), "other")


def exclusion_reason(row: pd.Series) -> str:
    """Return the first reason that puts a row outside the project scope, or an empty string."""
    name, unit = tr_lower(row["program_name"]), tr_lower(row["unit"])
    if row["university_type_raw"] not in ("DEVLET", "VAKIF"):
        return "1 KKTC or foreign university"
    if "(açıköğretim)" in name:
        return "2 open education"
    if "kktc uyruklu" in name:
        return "3 quota for KKTC nationals"
    if "kıbrıs" in unit or "kktc" in unit:
        return "4 campus located in KKTC"
    if row["quota"] == 0:
        return "5 zero quota"
    if "(iö)" in name:
        # Evening education exists only in 2023. These programs are not offered any more, so they
        # must not enter the 2024 department and university fill rates.
        return "6 evening education (2023 only)"
    return ""


def add_attributes(df: pd.DataFrame) -> pd.DataFrame:
    """Derive the static attributes from the names."""
    df = df.copy()
    df["exclusion_reason"] = df.apply(exclusion_reason, axis=1)
    lowered = df["program_name"].map(tr_lower)
    suffixes = lowered.map(SUFFIX.findall)
    df["field"] = lowered.str.split("(").str[0].str.strip()
    df["scholarship_type"] = suffixes.map(
        lambda s: next((SCHOLARSHIPS[x] for x in s if x in SCHOLARSHIPS), "none"))
    df["language"] = suffixes.map(
        lambda s: "English" if "ingilizce" in s else "other" if OTHER_LANGUAGES & set(s) else "Turkish")
    df["is_mtok"] = lowered.str.contains("m.t.o.k.", regex=False).astype(int)
    df["is_uolp"] = lowered.str.contains("uolp").astype(int)
    df["is_distance"] = lowered.str.contains("(uzaktan öğretim)", regex=False).astype(int)
    df["faculty_group"] = df["unit"].map(faculty_group)
    df["university_type"] = df["university_type_raw"].map({"DEVLET": "state", "VAKIF": "foundation"})

    mapping = pd.read_csv(DEMO / "data" / "external" / "university_mapping.csv")
    df = df.merge(mapping[["university", "city"]], on="university", how="left", validate="m:1")
    # A province in the program name, e.g. "Tıp (Ankara)", overrides the main campus.
    override = suffixes.map(lambda s: next((c for c in REGION_OF if tr_lower(c) in s), None))
    df["city"] = override.where(override.notna() & df["city"].notna(), df["city"])
    df["region"] = df["city"].map(REGION_OF)
    df["is_metropolitan"] = df["city"].isin(["İSTANBUL", "ANKARA", "İZMİR"]).astype(int)

    # Identity of a program apart from its code; suffix order is irrelevant.
    df["name_key"] = (df["university"] + "|" + df["field"] + "|"
                      + suffixes.map(lambda s: ",".join(sorted(s))))
    return df


def match_previous(cur: pd.DataFrame, prev: pd.DataFrame) -> pd.DataFrame:
    """Return the index of the previous-year row for each current row and how it was found.

    ÖSYM reuses codes: a code match counts only if department and scholarship also agree.
    Remaining rows are matched by name if the name is unique among unmatched rows on both sides.
    """
    by_code = prev.reset_index().set_index("program_code")
    same = cur[["program_code", "field", "scholarship_type"]].join(
        by_code[["index", "field", "scholarship_type"]], on="program_code", rsuffix="_prev")
    ok = same["field"].eq(same["field_prev"]) & same["scholarship_type"].eq(same["scholarship_type_prev"])
    result = pd.DataFrame({"prev_index": same["index"].where(ok), "match_type": np.where(ok, "code", "new")},
                          index=cur.index)
    result["code_reused"] = (same["index"].notna() & ~ok).astype(int)

    left_cur = cur.loc[~ok]
    left_prev = prev.drop(index=result["prev_index"].dropna().astype(int))
    left_cur = left_cur[~left_cur["name_key"].duplicated(keep=False)]
    left_prev = left_prev[~left_prev["name_key"].duplicated(keep=False)]
    lookup = pd.Series(left_prev.index, index=left_prev["name_key"])
    found = left_cur["name_key"].map(lookup).dropna()
    result.loc[found.index, "prev_index"] = found
    result.loc[found.index, "match_type"] = "name"
    return result


def fill_rate(frame: pd.DataFrame, key: str) -> pd.Series:
    """Seat-weighted fill rate per group (over-placement through transferred seats capped)."""
    seats = frame.assign(filled=frame[["placed", "quota"]].min(axis=1)).groupby(key)[["filled", "quota"]].sum()
    return seats["filled"] / seats["quota"]


def add_history(cur: pd.DataFrame, prev: pd.DataFrame) -> pd.DataFrame:
    """Add change, previous-year and competition features. `prev` holds in-scope rows only."""
    cur = cur.copy()
    match = match_previous(cur, prev)
    cur[["match_type", "code_reused"]] = match[["match_type", "code_reused"]]
    prev = prev.copy()
    prev["fill_rate"] = (prev["placed"] / prev["quota"]).clip(upper=1)
    prev["underfilled"] = (prev["placed"] < prev["quota"]).astype(float)
    prev["min_score_pct"] = prev.groupby("score_type")["min_score"].rank(pct=True)
    lag = prev.reindex(match["prev_index"]).set_axis(cur.index)

    cur["is_new_program"] = cur["match_type"].eq("new").astype(int)
    cur["quota_change"] = cur["quota"] - lag["quota"]
    cur["quota_change_pct"] = cur["quota_change"] / lag["quota"]
    cur["quota_trend"] = np.select(
        [cur["is_new_program"].eq(1), cur["quota_change"] > 0, cur["quota_change"] < 0],
        ["new", "increased", "decreased"], "same")
    cur["fill_rate_prev"] = lag["fill_rate"]
    cur["was_underfilled_prev"] = lag["underfilled"]
    cur["min_score_pct_prev"] = lag["min_score_pct"]
    cur["no_placement_prev"] = lag["placed"].eq(0).astype(float).where(lag["placed"].notna())
    cur["same_field_in_city"] = cur.groupby(["field", "city"])["program_code"].transform("size")
    cur["field_fill_rate_prev"] = cur["field"].map(fill_rate(prev, "field"))
    cur["university_fill_rate_prev"] = cur["university"].map(fill_rate(prev, "university"))
    return cur


def main() -> None:
    years = {}
    for year in (HISTORY_ONLY, *COHORTS):
        raw = pd.read_csv(INTERIM / f"table4_{year}.csv", dtype={"program_code": str})
        years[year] = add_attributes(raw)
    parts = []
    for cohort in COHORTS:
        cur, prev = years[cohort], years[cohort - 1]
        scoped = cur["exclusion_reason"].eq("")
        prev = prev[prev["exclusion_reason"].eq("")].reset_index(drop=True)
        parts += [add_history(cur[scoped], prev), cur[~scoped]]
    out = pd.concat(parts, ignore_index=True).rename(columns={"year": "cohort"})
    out["is_underfilled"] = (out["placed"] < out["quota"]).astype(int)
    outcome = ["placed", "min_score", "max_score", "school_first_placed",
               "school_first_min_score", "school_first_max_score"]
    out = out.rename(columns={c: f"outcome_{c}" for c in outcome}).drop(columns=["name_key"])
    out = out.sort_values(["cohort", "program_code"]).reset_index(drop=True)
    out.to_csv(DEMO / "data" / "processed" / "programs.csv", index=False, lineterminator="\n")

    print("rows:", len(out), "columns:", out.shape[1])
    s = out[out["exclusion_reason"].fillna("").eq("")]
    print(s.groupby("cohort").agg(rows=("is_underfilled", "size"), target=("is_underfilled", "mean"),
                                  new=("is_new_program", "sum"), reused=("code_reused", "sum")))
    print(pd.crosstab(s["cohort"], s["match_type"]))


if __name__ == "__main__":
    main()
