"""
04_crosswalk.py  -  Phase 1, step 4

Links each NSO soum code (e.g. 18104) to the soum shape in the UN/OCHA
boundary map (p-code e.g. MN8104), so the dataset can be drawn on a map.

Method:
  1. Guess the p-code from the NSO code: "MN" + digits 2-3 (aimag) + digits 4-5 (soum).
     (NSO 18104 -> MN8104; NSO 34804 -> MN4804)
  2. CHECK every guess by comparing the Mongolian soum names in both files
     (after removing spaces, hyphens and capital letters).
  3. List everything that did not match, on either side, for a human to review.

Inputs:  data/processed/places.csv, data/raw/boundaries/mng_admin2.geojson
Output:  data/processed/crosswalk_nso_to_map.csv
Map source: OCHA / National Statistical Office of Mongolia, COD-AB v01 (HDX).
"""
import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Human-reviewed decisions for the soums the automatic check could not confirm
# (reviewed 2026-11-22; see DECISIONS.md D8).
MANUAL = {
    "18531": ("MN8531", "manual: same soum, spelling differs (Өмнөговь / Өмнөгөвь)"),
    "26401": ("MN6401", "manual: same soum, NSO adds the word 'сум'"),
    "26301": ("MN6301", "manual: same soum, NSO adds the word 'сум'"),
    "18337": ("MN8340", "manual: map shape MN8340 is named Цэнгэл (area 6,459 km2, matches Tsengel) but uses code 40"),
    "18340": ("", "manual: not mapped - empty legacy entry; Tsagaannuur livestock is counted inside Nogoonnuur (NSO unit 1832567 9-р баг, Цагааннуур)"),
    "26770": ("", "manual: not mapped - empty legacy entry; Khatgal village livestock is counted inside Alag-Erdene (NSO bag 2670461 Хатгал тосгон)"),
}


def norm(s):
    return "".join(ch for ch in (s or "").lower() if ch.isalnum())


def main():
    places = [p for p in csv.DictReader(open(ROOT / "data/processed/places.csv", encoding="utf-8"))
              if p["level"] == "soum"]
    gj = json.load(open(ROOT / "data/raw/boundaries/mng_admin2.geojson", encoding="utf-8"))
    shapes = {f["properties"]["adm2_pcode"]: f["properties"] for f in gj["features"]}
    print(f"NSO soums: {len(places)}   map soums: {len(shapes)}")

    rows, used = [], set()
    for p in places:
        guess = "MN" + p["code"][1:3] + p["code"][3:5]
        s = shapes.get(guess)
        status = "no shape with that code"
        if p["code"] in MANUAL:
            guess, status = MANUAL[p["code"]]
            s = shapes.get(guess)
            if s:
                used.add(guess)
        elif s:
            same_mn = norm(s["adm2_name1"]) == norm(p["name_mn"])
            status = "matched (code + Mongolian name)" if same_mn else "code found but NAME DIFFERS"
            used.add(guess)
        rows.append({"nso_code": p["code"], "nso_name_en": p["name_en"], "nso_name_mn": p["name_mn"],
                     "aimag_name_en": p["aimag_name_en"],
                     "map_pcode": guess if s else "",
                     "map_name_en": s["adm2_name"] if s else "",
                     "map_name_mn": s["adm2_name1"] if s else "",
                     "map_area_sqkm": round(s["area_sqkm"], 1) if s else "",
                     "map_center_lat": s["center_lat"] if s else "",
                     "map_center_lon": s["center_lon"] if s else "",
                     "status": status})

    out = ROOT / "data/processed/crosswalk_nso_to_map.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    from collections import Counter
    print("\nResult:", dict(Counter(r["status"] for r in rows)))
    print("\nNSO soums that need a human look:")
    for r in rows:
        if not r["status"].startswith(("matched", "manual")):
            print(f"  {r['nso_code']} {r['nso_name_mn']} ({r['nso_name_en']}, {r['aimag_name_en']}) "
                  f"-> map {r['map_pcode'] or '-'} {r['map_name_mn']}  [{r['status']}]")
    print("\nMap shapes no NSO soum points to:")
    for code, s in sorted(shapes.items()):
        if code not in used:
            print(f"  {code} {s['adm2_name1']} ({s['adm2_name']}, {s['adm1_name']})")
    print(f"\nsaved -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
