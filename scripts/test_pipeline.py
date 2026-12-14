"""Checks for the data pipeline. Run: python3 scripts/test_pipeline.py"""
import numpy as np
import pandas as pd

from build_dataset import COHORTS, add_attributes, exclusion_reason, faculty_group, match_previous
from parse_osym import DEMO, INTERIM, RAW_PATTERNS, check_table1, parse_year, read_raw, tr_lower


def row(**kw) -> pd.Series:
    base = dict(program_name="Hukuk", unit="Hukuk Fakültesi", university_type_raw="DEVLET", quota=10)
    return pd.Series(base | kw)


def test_text_rules() -> None:
    assert tr_lower("IĞDIR İLİ") == "ığdır ili"
    assert exclusion_reason(row()) == ""
    assert exclusion_reason(row(program_name="Hukuk (KKTC UYRUKLU)")).startswith("3")
    assert exclusion_reason(row(program_name="Hukuk (KKTC Uyruklu)")).startswith("3")
    assert exclusion_reason(row(program_name="Tarih (Açıköğretim)")).startswith("2")
    assert exclusion_reason(row(program_name="Tarih (Uzaktan Öğretim)")) == ""
    assert exclusion_reason(row(unit="İTÜ-KKTC Eğitim Araştırma Yerleşkesi")).startswith("4")
    assert exclusion_reason(row(program_name="İşletme (İÖ)")).startswith("6")
    assert exclusion_reason(row(program_name="Fizik (İngilizce) (İÖ)")).startswith("6")
    assert faculty_group("MÜHENDİSLİK FAKÜLTESİ") == faculty_group("Mühendislik Fakültesi") == "engineering"


def test_attributes() -> None:
    df = pd.DataFrame({"program_code": ["1", "2"], "program_name": ["Tıp (İngilizce) (%50 İndirimli)", "Tıp (Ankara)"],
                       "unit": ["Tıp Fakültesi"] * 2, "university_type_raw": ["VAKIF", "DEVLET"], "quota": [5, 5],
                       "university": ["KOÇ ÜNİVERSİTESİ (İSTANBUL)", "SAĞLIK BİLİMLERİ ÜNİVERSİTESİ (İSTANBUL)"]})
    out = add_attributes(df)
    assert out["field"].tolist() == ["tıp", "tıp"]
    assert out["scholarship_type"].tolist() == ["50", "none"]
    assert out["language"].tolist() == ["English", "Turkish"]
    assert out["city"].tolist() == ["İSTANBUL", "ANKARA"]


def test_matching() -> None:
    cols = ["program_code", "field", "scholarship_type", "name_key"]
    prev = pd.DataFrame([["A", "hukuk", "full", "k1"], ["B", "tarih", "none", "k2"], ["C", "ebelik", "none", "k3"]], columns=cols)
    cur = pd.DataFrame([["A", "hukuk", "full", "k1"], ["B", "tıp", "none", "k9"], ["Z", "ebelik", "none", "k3"]], columns=cols)
    m = match_previous(cur, prev)
    assert m["match_type"].tolist() == ["code", "new", "name"]
    assert m["code_reused"].tolist() == [0, 1, 0]


def test_files() -> None:
    for year in RAW_PATTERNS:
        raw = read_raw(year)
        fresh = parse_year(year, raw)
        check_table1(year, fresh, raw)  # raises ValueError on a mismatch
        saved = pd.read_csv(INTERIM / f"table4_{year}.csv", dtype={"program_code": str})
        pd.testing.assert_frame_equal(fresh, saved, check_dtype=False)


def test_processed() -> None:
    d = pd.read_csv(DEMO / "data/processed/programs.csv", dtype={"program_code": str})
    s = d[d["exclusion_reason"].isna()]
    assert not d.duplicated(["cohort", "program_code"]).any()
    assert sorted(d["cohort"].unique()) == list(COHORTS)
    assert s["city"].notna().all() and s["region"].notna().all()
    assert (s["is_underfilled"] == (s["outcome_placed"] < s["quota"])).all()
    # Recompute lag features through an independent path for every code match.
    for cohort in COHORTS:
        prev = pd.read_csv(INTERIM / f"table4_{cohort - 1}.csv", dtype={"program_code": str}).set_index("program_code")
        cur = s[(s["cohort"] == cohort) & s["match_type"].eq("code")]
        old = prev.loc[cur["program_code"]]
        assert np.allclose(cur["fill_rate_prev"], np.minimum(old["placed"] / old["quota"], 1))
        assert (cur["quota_change"].to_numpy() == (cur["quota"].to_numpy() - old["quota"].to_numpy())).all()
    lag = ["fill_rate_prev", "was_underfilled_prev", "quota_change", "no_placement_prev"]
    assert s.loc[s["is_new_program"].eq(1), lag].isna().all().all()
    assert s.loc[s["is_new_program"].eq(0), lag].notna().all().all()


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
