"""
03_build_panels.py  -  Phase 1, step 3

Turns the three downloaded NSO tables into clean, analysis-ready files.
Reads only files already on disk (no internet needed).

Makes:
  data/processed/places.csv
      One row per place (country, region, aimag, soum) with its NSO code,
      official English name and Mongolian name.
  data/processed/soum_panel_2012_2025.csv
      One row per soum per year (2012-2025), one column set per species.
  data/processed/aimag_panel_1971_2025.csv
      Same idea, one row per aimag per year (1971-2025).

Key definitions (see DECISIONS.md D7):
  head_start      = animals counted at the end of the PREVIOUS year
                    (= start of the winter/year the deaths happened in)
  adult_losses    = adult animals lost during the year (NSO, all causes)
  disease_deaths  = animals died from diseases (NSO)
  mortality_pct   = adult_losses / head_start x 100
  The year Y row describes the winter Y-1/Y (e.g. 2024 = winter 2023/24),
  because the deadliest months of a dzud (Jan-Apr) fall in year Y.
Units: NSO publishes thousand heads with 3 decimals; we convert to heads.
"""
import csv
import glob
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TABLES = {"count": "DT_NSO_1001_021V1", "loss": "DT_NSO_1001_029V1",
          "disease": "DT_NSO_1001_013V3"}
FILES = {"count": "nso_livestock_count_soum_long.csv",
         "loss": "nso_adult_losses_soum_long.csv",
         "disease": "nso_disease_deaths_soum_long.csv"}
SPECIES = ["Total", "Horse", "Cattle", "Camel", "Sheep", "Goat"]
LEVEL = {1: "region", 3: "aimag", 5: "soum"}

# Places that need an explanation (checked 2026-11-22; see DECISIONS.md D8)
NOTES = {
    "26770": "Khatgal is a village (tosgon) inside Alag-Erdene soum. Its livestock is counted in "
             "Alag-Erdene (26704) as unit 2670461 'Хатгал тосгон'; this separate entry is always zero.",
    "26704": "Includes Khatgal village (NSO unit 2670461 'Хатгал тосгон').",
    "18340": "Tsagaannuur is a village (tosgon) inside Nogoonnuur soum. NSO lists '9-р баг, Цагааннуур' "
             "(1832567) inside Nogoonnuur (18325); this separate entry is always zero.",
    "18325": "Includes Tsagaannuur (NSO unit 1832567 '9-р баг, Цагааннуур').",
}


def region_names(table):
    path = sorted(glob.glob(str(ROOT / "data/raw/nso" / table / "metadata_*.json")))[-1]
    meta = json.load(open(path, encoding="utf-8"))
    reg = next(v for v in meta["variables"] if v["text"] == "Region")
    return {c: t.strip() for c, t in zip(reg["values"], reg["valueTexts"])}


def load(kind):
    data = {}
    with open(ROOT / "data/interim" / FILES[kind], encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = r["value_thousand_heads"]
            data[(r["region_code"], r["type_of_livestock"], int(r["year"]))] = (
                round(float(v) * 1000) if v not in ("", None) else None)
    return data


def build_places():
    mn = region_names(TABLES["count"])
    en = region_names(TABLES["loss"])
    assert set(mn) == set(en), "codes differ between tables"
    rows = []
    for code in mn:
        if len(code) > 5:
            continue
        lvl = "national" if code == "0" else LEVEL[len(code)]
        aimag = code[:3] if len(code) >= 3 else ""
        rows.append({"code": code, "level": lvl,
                     "aimag_code": aimag,
                     "aimag_name_en": en.get(aimag, ""), "aimag_name_mn": mn.get(aimag, ""),
                     "name_en": en[code], "name_mn": mn[code],
                     "is_ulaanbaatar": int(code.startswith("511") or code == "5"),
                     "note": NOTES.get(code, "")})
    return rows


LOW_LOSS_PCT = 0.05      # deaths below 0.05% of the herd ...
LOW_LOSS_HERD = 20000    # ... in a soum with at least 20,000 animals -> flagged


def analysis_flags(p, row):
    """Decide whether a soum-winter enters the analysis (DECISIONS.md D10).
    Nothing is filled in or changed; rows are only marked."""
    hs, lo = row["total_head_start"], row["total_adult_losses"]
    if p["is_ulaanbaatar"]:
        reason = "Ulaanbaatar district"
    elif p["note"].startswith(("Khatgal is", "Tsagaannuur is")):
        reason = "village counted inside another soum"
    elif hs is None:
        reason = "no livestock count for previous year"
    elif lo is None:
        reason = "deaths not published"
    elif hs == 0:
        reason = "no livestock at start of year"
    else:
        reason = ""
    low = int(not reason and hs >= LOW_LOSS_HERD and lo / hs * 100 < LOW_LOSS_PCT)
    return {"in_analysis": int(reason == ""), "exclude_reason": reason,
            "flag_rounded_2012_2013": int(row["year"] in (2012, 2013)),
            "flag_very_low_deaths": low}


def panel(places, level, years, C, L, D):
    out = []
    for p in places:
        if p["level"] != level:
            continue
        for y in years:
            row = {"code": p["code"], "name_en": p["name_en"], "name_mn": p["name_mn"]}
            if level == "soum":
                row.update({"aimag_code": p["aimag_code"], "aimag_name_en": p["aimag_name_en"],
                            "is_ulaanbaatar": p["is_ulaanbaatar"]})
            row.update({"year": y, "winter": f"{y-1}/{str(y)[2:]}"})
            for s in SPECIES:
                k = s.lower()
                hs = C.get((p["code"], s, y - 1))
                he = C.get((p["code"], s, y))
                lo = L.get((p["code"], s, y))
                di = D.get((p["code"], s, y))
                row[f"{k}_head_start"] = hs
                row[f"{k}_head_end"] = he
                row[f"{k}_adult_losses"] = lo
                row[f"{k}_disease_deaths"] = di
                row[f"{k}_mortality_pct"] = (round(lo / hs * 100, 2)
                                             if lo is not None and hs else None)
            if level == "soum":
                row.update(analysis_flags(p, row))
            out.append(row)
    return out


def save(rows, name):
    path = ROOT / "data/processed" / name
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"saved {len(rows):>6} rows x {len(rows[0])} columns -> data/processed/{name}")


def audit(rows, label):
    print(f"\nAudit: {label}")
    n = len(rows)
    for col in ["total_head_start", "total_adult_losses", "total_mortality_pct"]:
        miss = sum(r[col] is None for r in rows)
        print(f"  {col:22} missing {miss} of {n}")
    m = [r["total_mortality_pct"] for r in rows if r["total_mortality_pct"] is not None]
    m.sort()
    if m:
        print(f"  total mortality %: min {m[0]}, median {m[len(m)//2]}, max {m[-1]}")
    over = [r for r in rows if (r["total_mortality_pct"] or 0) > 100]
    print(f"  rows with mortality above 100% (impossible, must check): {len(over)}")
    for r in over[:10]:
        print("   ", r["name_en"], r["year"], r["total_head_start"], r["total_adult_losses"])
    bad = 0
    for r in rows:
        parts = [r[f"{s}_adult_losses"] for s in ["horse", "cattle", "camel", "sheep", "goat"]]
        if r["total_adult_losses"] is not None and None not in parts:
            if abs(sum(parts) - r["total_adult_losses"]) > 2:
                bad += 1
    print(f"  rows where species don't add up to Total losses: {bad}")


def main():
    C, L, D = load("count"), load("loss"), load("disease")
    places = build_places()
    save(places, "places.csv")
    soum = panel(places, "soum", range(2012, 2026), C, L, D)
    save(soum, "soum_panel_2012_2025.csv")
    aimag = panel(places, "aimag", range(1971, 2026), C, L, D)
    save(aimag, "aimag_panel_1971_2025.csv")
    audit(soum, "soum panel 2012-2025")
    audit(aimag, "aimag panel 1971-2025")
    from collections import Counter
    print("\nSoum-winters in the analysis:", sum(r["in_analysis"] for r in soum), "of", len(soum))
    print("Excluded, by reason:", dict(Counter(r["exclude_reason"] for r in soum if r["exclude_reason"])))
    print("Flagged very low deaths (kept, check later):", sum(r["flag_very_low_deaths"] for r in soum))
    print("\nWorst soum-winters (total mortality %):")
    for r in sorted((r for r in soum if r["total_mortality_pct"] is not None),
                    key=lambda r: -r["total_mortality_pct"])[:10]:
        print(f"  {r['winter']} {r['name_en']:16} ({r['aimag_name_en']:12}) "
              f"{r['total_mortality_pct']:6}%  lost {r['total_adult_losses']:,} of {r['total_head_start']:,}")


if __name__ == "__main__":
    main()
