"""
01_test_download.py  -  TEST ONLY (Phase 1, step 1)

Question: can we download NSO livestock counts with a script?

What it does:
  1. Asks the NSO data portal for the description of table DT_NSO_1001_021V1
     (NUMBER OF LIVESTOCK, by type, bag/soum/aimag, by year) and saves it.
  2. Downloads head counts for: the whole country, Bayan-Olgii aimag (code 183)
     and every soum in it, for the years 2020-2024, all 5 species + total.
  3. Saves the untouched download in data/raw/ and a tidy table in data/interim/.
  4. Runs two checks:
       A. Our 2024 national numbers vs NSO's published 2024 bulletin.
       B. Do the soums add up to the aimag total?

Uses only Python's built-in tools, so nothing needs installing.
Source: National Statistics Office of Mongolia (CC BY 4.0).
"""
import csv
import datetime
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
TABLE = "DT_NSO_1001_021V1"
URL = ("https://data.1212.mn/api/v1/en/NSO/Industry,%20service/Livestock/"
       + TABLE + ".px")
TODAY = datetime.date.today().isoformat()
AIMAG = "183"                      # Bayan-Olgii
YEARS = ["2020", "2021", "2022", "2023", "2024"]

# NSO year-end 2024 livestock bulletin, table of totals, thousand heads (accessed 2026-11-20):
# https://downloads.1212.mn/LIw4s_EFj0rbSK-PjdqG-Ml32-0z_2eJB-caGto_.pdf
# 2021-2023 columns are final figures. The 2024 column was the first (preliminary)
# release; the database was revised later (see DECISIONS.md D5).
OFFICIAL = {
    "2021": {"Total": 67343.8, "Horse": 4324.4, "Cattle": 5022.2, "Camel": 454.0, "Sheep": 31087.0, "Goat": 26456.1},
    "2022": {"Total": 71121.5, "Horse": 4821.1, "Cattle": 5512.8, "Camel": 470.5, "Sheep": 32747.7, "Goat": 27569.4},
    "2023": {"Total": 64681.9, "Horse": 4829.7, "Cattle": 5350.8, "Camel": 473.9, "Sheep": 29409.4, "Goat": 24618.2},
    "2024": {"Total": 57647.9, "Horse": 4683.1, "Cattle": 5074.4, "Camel": 480.6, "Sheep": 24490.4, "Goat": 22919.4},
}
FINAL_YEARS = ["2021", "2022", "2023"]   # must match to 0.1; 2024 reported only


def ask(url, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "Content-Type": "application/json",
        "User-Agent": "dzud-risk student research (github.com/delgerbat1/dzud-risk)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8-sig"))


def level(code):
    if code == "0":
        return "national"
    return {1: "region", 3: "aimag", 5: "soum", 7: "bag"}.get(len(code), "other")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)

    # 1. Table description
    print("Step 1: asking NSO for the table description...")
    meta = ask(URL)
    (RAW / f"{TABLE}_metadata_{TODAY}.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    v = {var["text"]: var for var in meta["variables"]}
    sp, reg, yr = v["Type of livestock"], v["Region"], v["Year"]
    print(f"  {len(reg['values'])} regions, years {yr['valueTexts'][-1]}-{yr['valueTexts'][0]}")

    region_name = dict(zip(reg["values"], reg["valueTexts"]))
    species_name = dict(zip(sp["values"], sp["valueTexts"]))
    year_text = dict(zip(yr["values"], yr["valueTexts"]))
    year_codes = [c for c, t in year_text.items() if t in YEARS]
    soums = [c for c in reg["values"] if len(c) == 5 and c.startswith(AIMAG)]
    regions = ["0", AIMAG] + soums
    print(f"  {region_name[AIMAG]}: {len(soums)} soums found")

    # 2. Download
    print("Step 2: downloading the numbers...")
    body = {"query": [
        {"code": sp["code"], "selection": {"filter": "item", "values": sp["values"]}},
        {"code": reg["code"], "selection": {"filter": "item", "values": regions}},
        {"code": yr["code"], "selection": {"filter": "item", "values": year_codes}}],
        "response": {"format": "json"}}
    result = ask(URL, body)
    (RAW / f"{TABLE}_test_{AIMAG}_{TODAY}.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")

    # 3. Tidy table: one row per species x region x year
    key_cols = [c["code"] for c in result["columns"] if c.get("type") != "c"]
    rows = []
    for d in result["data"]:
        k = dict(zip(key_cols, d["key"]))
        raw = d["values"][0]
        try:
            val = float(raw)
        except ValueError:
            val = None
        rc = k[reg["code"]]
        rows.append({
            "table_id": TABLE,
            "species": species_name[k[sp["code"]]],
            "region_code": rc,
            "region_level": level(rc),
            "region_name_mn": region_name[rc],
            "year": year_text[k[yr["code"]]],
            "head_thousand": val,
            "value_as_published": raw})
    out = INTERIM / f"test_livestock_{AIMAG}_2020_2024.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"  saved {len(rows)} rows to {out.relative_to(ROOT)}")

    # 4A. Check against the official bulletin
    print("\nCheck A: national totals vs NSO 2024 bulletin (thousand heads)")
    ok_a = True
    for y, figs in OFFICIAL.items():
        for s_, official in figs.items():
            ours = next((r["head_thousand"] for r in rows if r["region_code"] == "0"
                         and r["year"] == y and r["species"] == s_), None)
            diff = None if ours is None else round(ours - official, 1)
            match = diff is not None and abs(diff) <= 0.1
            if y in FINAL_YEARS:
                flag = "OK" if match else "MISMATCH"
                ok_a &= match
            else:
                flag = "OK" if match else "revised since first release (expected)"
            print(f"  {y} {s_:7} ours={ours}  official={official}  diff={diff}  {flag}")

    # 4B. Do soums add up to the aimag?
    print(f"\nCheck B: sum of soums vs {region_name[AIMAG]} aimag total")
    ok_b = True
    for y in YEARS:
        for s in species_name.values():
            aim = next((r["head_thousand"] for r in rows if r["region_code"] == AIMAG
                        and r["year"] == y and r["species"] == s), None)
            tot = sum(r["head_thousand"] or 0 for r in rows if r["region_level"] == "soum"
                      and r["year"] == y and r["species"] == s)
            gap = None if aim is None else round(tot - aim, 1)
            if gap is None or abs(gap) > 0.5:
                ok_b = False
                print(f"  {y} {s:7} soums={round(tot,1)} aimag={aim} gap={gap}")
    if ok_b:
        print("  All years and species: soums add up to the aimag (within 0.5 thousand).")

    missing = sum(r["head_thousand"] is None for r in rows)
    print(f"\nMissing values: {missing} of {len(rows)}")
    print("RESULT:", "PASS" if ok_a and ok_b and missing == 0 else "NEEDS A LOOK")


if __name__ == "__main__":
    main()
