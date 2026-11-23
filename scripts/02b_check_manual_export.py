"""
02b_check_manual_export.py  -  verification (Rule 1)

Compares our script downloads of the three NSO tables with copies exported by
hand from NSO's website in Mongolian (Excel), saved in data/raw/nso/manual_exports/.
Every national, regional, aimag and soum value for every species and year is
compared (bags and repeated names are skipped).
Needs: pip install openpyxl
Result on 2026-11-22: counts 83,664 / losses 82,170 / disease deaths 52,290
values compared, 0 differences in all three.
"""
import csv
import glob
import pathlib

import openpyxl

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPECIES = {"Бүгд": "Total", "Адуу": "Horse", "Үхэр": "Cattle", "Тэмээ": "Camel", "Хонь": "Sheep", "Ямаа": "Goat"}
TABLES = {"DT_NSO_1001_021V1": "nso_livestock_count_soum_long.csv",
          "DT_NSO_1001_029V1": "nso_adult_losses_soum_long.csv",
          "DT_NSO_1001_013V3": "nso_disease_deaths_soum_long.csv"}


def main():
    mn = {r["code"]: r["name_mn"] for r in csv.DictReader(open(ROOT / "data/processed/places.csv", encoding="utf-8"))}
    mn["0"] = "Total"
    for table, ours_file in TABLES.items():
        path = sorted(glob.glob(str(ROOT / f"data/raw/nso/manual_exports/{table}_*.xlsx")))[-1]
        rows = list(openpyxl.load_workbook(path, read_only=True).worksheets[0].iter_rows(values_only=True))
        years = [str(y) for y in rows[2][2:] if y]
        ours = {}
        for r in csv.DictReader(open(ROOT / "data/interim" / ours_file, encoding="utf-8")):
            name = mn.get(r["region_code"])
            if name:
                ours.setdefault((r["type_of_livestock"], name, r["year"]), []).append(r["value_as_published"])
        sp, compared, diffs = None, 0, []
        for row in rows[3:]:
            if row[0] in SPECIES:
                sp = SPECIES[row[0]]
            if sp is None or row[1] is None:
                continue
            name = "Total" if row[1] == "Улсын дүн" else row[1]
            for y, v in zip(years, row[2:]):
                got = ours.get((sp, name, y))
                if not got or len(got) != 1:
                    continue
                o = None if got[0] == ".." else float(got[0])
                x = None if v in (None, "..", "-") else float(v)
                compared += 1
                if (o is None) != (x is None) or (o is not None and abs(o - x) > 0.0005):
                    diffs.append(((sp, name, y), got[0], v))
        print(f"{table}: '{rows[0][0][:60]}' - {compared} values compared, {len(diffs)} differences")
        for d in diffs[:5]:
            print("   ", d)


if __name__ == "__main__":
    main()
