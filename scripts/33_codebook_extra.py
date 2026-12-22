"""33_codebook_extra.py - codebook for the 30 extra NSO tables (D60).

What it does, in plain words:
  For every cleaned table in data/processed/extra/ it lists each column with its
  meaning in English and Mongolian, the unit of 'value', the NSO table id and NSO's own
  definition (first sentence of the table's note). Units are taken from NSO's metadata;
  where NSO's label is a typo, in Mongolian only, or unclear, we rewrite it and say so
  in the 'unit_note' column. Output: docs/codebook_extra.csv
"""
import csv, glob, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
EX = ROOT / "data/processed/extra"

COMMON = {
    "place_code": ("NSO place code: 0 national, 1 digit region, 3 digits aimag, 5 digits soum; stations have their own codes",
                   "ҮСХ-ны газрын код: 0 улс, 1 оронтой бүс, 3 оронтой аймаг, 5 оронтой сум"),
    "place_name_en": ("Place name in English, as NSO writes it", "Газрын нэр, англиар"),
    "place_name_mn": ("Place name in Mongolian, as NSO writes it", "Газрын нэр, монголоор"),
    "level": ("national, region, aimag, soum or station", "Түвшин: улс, бүс, аймаг, сум, станц"),
    "aimag_code": ("3-digit code of the aimag the place belongs to (blank for national and regions)", "Харьяалах аймгийн код"),
    "period": ("Period as NSO writes it: year (2025), quarter (2025-3 = running total Jan to Sep) or month (2025-01)",
               "Хугацаа: он, улирал (өсөн нэмэгдэх дүнгээр), сар"),
    "year": ("Calendar year of the period", "Он"),
    "value": ("The number NSO published (blank cells are dropped)", "ҮСХ-ны нийтэлсэн тоо"),
}
UNIT_FIX = {   # NSO label -> (our unit, Mongolian, note)
    "thousan heads": ("thousand heads", "мянган толгой", "NSO label misspelled 'thousan heads'"),
    "Толгой": ("heads", "толгой", "NSO English table labels the unit in Mongolian"),
    "Мянган толгой": ("thousand heads", "мянган толгой", "NSO English table labels the unit in Mongolian"),
    "Heads@survival_rate_per_100_females_aimag": ("young animals raised per 100 breeding females", "100 эхэд ногдох бойжуулсан төл",
                                                  "NSO labels this 'Heads'; by its own definition it is young survived / breeding females x 100"),
    "number@livestock_theft_aimag": ("cases", "хэрэг", "NSO labels this 'number'; it counts theft cases (Criminal Code art. 17.12), not animals"),
    "Number@station_snowstorm_days_monthly": ("days", "өдөр", "NSO labels this 'Number'; it counts days with a storm"),
    "other": ("see the indicator name (number, million hectares, billion togrogs, thousand heads)", "үзүүлэлтийн нэрийг харна уу",
              "NSO labels this 'other'; each indicator carries its unit in its name"),
    "togrogs": ("togrogs per unit of product (per kg for wool, cashmere and meat; per piece for hides)", "төгрөг", "UNVERIFIED: the per-kg / per-piece split is NSO's usual practice but is not stated in this table's metadata"),
    "tn": ("tonnes, in fodder units", "тонн, тэжээлийн нэгжээр", ""),
    "ha": ("hectares", "га", ""),
    "thousand togrogs": ("thousand togrogs", "мянган төгрөг", "quarterly values are running totals since January"),
}
UNIT_MN = {"thousand tonnes": "мянган тонн", "thousand heads": "мянган толгой", "heads": "толгой", "person": "хүн",
           "thousand households": "мянган өрх", "household": "өрх", "households": "өрх", "pieces": "ширхэг",
           "number": "тоо", "degree celsius": "°C", "mm": "мм", "thousand hectares": "мянган га"}


def main():
    man = {r["name"]: r for r in csv.DictReader(open(EX / "_manifest.csv", encoding="utf-8"))}
    out = []
    for name, m in man.items():
        part = sorted(glob.glob(str(ROOT / f"data/raw/nso_extra/{m['table_id']}/part001_*.json")))[0]
        j = json.load(open(part, encoding="utf-8"))
        s = json.dumps(j, ensure_ascii=False)
        i = s.find('"base"')
        raw_unit = s[i + 9:s.find('"', i + 9)] if i >= 0 else ""
        note = (j.get("note") or [""])[0].replace("\r", " ").replace("\n", " ").strip()
        note = note.split(". ")[0].rstrip(".") + "." if note else ""
        key = f"{raw_unit}@{name}"
        if key in UNIT_FIX:
            unit, unit_mn, unit_note = UNIT_FIX[key]
        elif raw_unit in UNIT_FIX:
            unit, unit_mn, unit_note = UNIT_FIX[raw_unit]
        else:
            unit, unit_mn, unit_note = raw_unit.lower(), UNIT_MN.get(raw_unit.lower(), ""), ""
        if "quarter" in name and "quarterly values" not in unit_note:
            unit_note = (unit_note + "; " if unit_note else "") + "quarterly values are running totals since January"
        header = next(csv.reader(open(EX / f"{name}.csv", encoding="utf-8")))
        for col in header:
            if col in COMMON:
                en, mn = COMMON[col]
            elif col.endswith("_depth"):
                d = col[:-6].replace("_", " ")
                en, mn = (f"Level of the '{d}' category: 0 = total, 1 = part of it, 2 = part of a part", "Ангиллын түвшин: 0 нийт, 1 дэд")
            elif col.endswith("_en"):
                d = col[:-3].replace("_", " ")
                en, mn = (f"Category ({d}), NSO's English label", "Ангилал, англиар")
            elif col.endswith("_mn"):
                d = col[:-3].replace("_", " ")
                en, mn = (f"Category ({d}), NSO's Mongolian label", "Ангилал, монголоор")
            else:
                en, mn = ("", "")
            row = {"table": name, "column": col, "meaning_en": en, "meaning_mn": mn,
                   "unit": unit if col == "value" else "", "unit_mn": unit_mn if col == "value" else "",
                   "unit_note": unit_note if col == "value" else "",
                   "nso_table": m["table_id"], "nso_definition_en": note if col == "value" else "",
                   "source_url": m["source_url"] if col == "value" else ""}
            out.append(row)
    # official insurance thresholds (script 34, D61) - not an NSO table
    TH = [("insurance_year", "Year the losses are counted (June census) and paid; covers the winter before", "Даатгалын жил", ""),
          ("soum_code", "NSO 5-digit soum code", "Сумын код", ""), ("soum_name_en", "Soum name, English (NSO)", "Сумын нэр, англиар", ""),
          ("soum_name_mn", "Soum name, Mongolian (NSO)", "Сумын нэр, монголоор", ""), ("aimag_code", "NSO 3-digit aimag code", "Аймгийн код", ""),
          ("aimag_name_en", "Aimag name, English", "Аймгийн нэр", ""),
          ("first_threshold_pct", "First threshold: death rate of a species above which insurance pays (below it the herder carries the loss)", "Нэгдүгээр босго үзүүлэлт", "% of adult animals"),
          ("second_threshold_pct", "Second threshold: above it the state reinsurer, not the insurer, pays", "Хоёрдугаар босго үзүүлэлт", "% of adult animals"),
          ("set_for", "'aimag-wide' = one row for all soums of the aimag; 'soum' = row for this soum", "Аймгаар эсвэл сумаар тогтоосон", ""),
          ("name_in_resolution", "Aimag / soum exactly as written in the resolution", "Тогтоолд бичсэн нэр", ""),
          ("resolution", "Government resolution that set the thresholds", "Засгийн газрын тогтоол", ""),
          ("resolution_date", "Date of the resolution", "Тогтоолын огноо", ""), ("source_url", "legalinfo.mn page of the resolution or its appendix", "Эх сурвалж", "")]
    for col, en, mn, unit in TH:
        out.append({"table": "insurance_thresholds_2015_2028", "column": col, "meaning_en": en, "meaning_mn": mn,
                    "unit": unit, "unit_mn": "том малын %" if unit else "", "unit_note": "",
                    "nso_table": "", "nso_definition_en": "Law on Index-based Livestock Insurance (2014), art. 7" if col == "first_threshold_pct" else "",
                    "source_url": "https://legalinfo.mn/mn/detail/10485" if col == "first_threshold_pct" else ""})
    path = ROOT / "docs/codebook_extra.csv"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    print(f"wrote {path.relative_to(ROOT)}: {len(out)} columns in {len(man)} tables")


if __name__ == "__main__":
    main()
