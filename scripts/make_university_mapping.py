"""Create data/external/university_mapping.csv (university, city, region).

The city is the province in parentheses, else the province that starts the name.
Universities covered by neither rule are listed by hand in MANUAL_CITY.
"""
import re

import pandas as pd

from parse_osym import DEMO, INTERIM

REGIONS = {
    "Marmara": "İSTANBUL EDİRNE KIRKLARELİ TEKİRDAĞ ÇANAKKALE KOCAELİ YALOVA SAKARYA BİLECİK BURSA BALIKESİR",
    "Aegean": "İZMİR MANİSA AYDIN DENİZLİ KÜTAHYA AFYONKARAHİSAR UŞAK MUĞLA",
    "Mediterranean": "ADANA OSMANİYE ANTALYA BURDUR HATAY ISPARTA MERSİN KAHRAMANMARAŞ",
    "Central Anatolia": "AKSARAY ANKARA ÇANKIRI ESKİŞEHİR KARAMAN KAYSERİ KIRIKKALE KIRŞEHİR KONYA NEVŞEHİR NİĞDE SİVAS YOZGAT",
    "Black Sea": "AMASYA ARTVİN BARTIN BAYBURT BOLU ÇORUM DÜZCE GİRESUN GÜMÜŞHANE KARABÜK KASTAMONU ORDU RİZE SAMSUN SİNOP TOKAT TRABZON ZONGULDAK",
    "Eastern Anatolia": "AĞRI ARDAHAN BİNGÖL BİTLİS ELAZIĞ ERZİNCAN ERZURUM HAKKARİ IĞDIR KARS MALATYA MUŞ TUNCELİ VAN",
    "Southeastern Anatolia": "ADIYAMAN BATMAN DİYARBAKIR GAZİANTEP KİLİS MARDİN SİİRT ŞANLIURFA ŞIRNAK",
}
REGION_OF = {city: region for region, cities in REGIONS.items() for city in cities.split()}
MANUAL_CITY = {
    "GEBZE TEKNİK ÜNİVERSİTESİ": "KOCAELİ",
    "TÜRK-JAPON BİLİM VE TEKNOLOJİ ÜNİVERSİTESİ": "İSTANBUL",
}


def find_city(university: str) -> str:
    """Return the province of the main campus."""
    if university in MANUAL_CITY:
        return MANUAL_CITY[university]
    in_parentheses = re.search(r"\(([^)]+)\)$", university)
    city = in_parentheses.group(1) if in_parentheses else university.split()[0]
    if city not in REGION_OF:
        raise KeyError(f"no province found for {university!r}")
    return city


def main() -> None:
    frames = [pd.read_csv(path, dtype={"program_code": str}) for path in sorted(INTERIM.glob("table4_*.csv"))]
    df = pd.concat(frames)
    df = df[df["university_type_raw"].isin(["DEVLET", "VAKIF"])]
    mapping = pd.DataFrame({"university": sorted(df["university"].unique())})
    mapping["city"] = mapping["university"].map(find_city)
    mapping["region"] = mapping["city"].map(REGION_OF)
    mapping.to_csv(DEMO / "data" / "external" / "university_mapping.csv", index=False, lineterminator="\n")
    print(f"mapping: {len(mapping)} universities, {mapping.city.nunique()} cities, {len(MANUAL_CITY)} set by hand")


if __name__ == "__main__":
    assert len(REGION_OF) == 81, len(REGION_OF)
    main()
