"""34_insurance_thresholds.py - official index-insurance thresholds for every soum, 2015-2028 (D61).

What it does, in plain words:
  The government sets the livestock index insurance thresholds by resolution, each with an
  appendix table. We saved all five appendices from legalinfo.mn in data/raw/legal/:
    2015 No.123 and 2018 No.33  -> web pages (the site shows the table as text)
    2020 No.219, 2023 No.473, 2026 No.39 -> Word files (downloaded as published)
  This script reads the five tables, gives every soum the thresholds that applied to it in
  each insurance year (an aimag-wide row applies to all of its soums), matches the Mongolian
  soum names to NSO soum codes, and writes data/processed/insurance_thresholds_2015_2028.csv.
  It stops with an error if any row of a table cannot be matched to a soum.
"""
import csv, html, pathlib, re, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/legal"

# resolution, date, insurance years it set, file, source page (accessed 2026-12-15)
TABLES = [
    ("2015 No.123", "2015-03-30", range(2015, 2018), "appendix_page_206693.html", "https://legalinfo.mn/mn/detail?lawId=206693&showType=1"),
    ("2018 No.33", "2018-01-31", range(2018, 2021), "appendix_page_208238.html", "https://legalinfo.mn/mn/detail?lawId=208238&showType=1"),
    ("2020 No.219", "2020-12-16", range(2021, 2024), "appendix_2020_219_thresholds_2021_2023.docx", "https://legalinfo.mn/mn/detail?lawId=16123495517411"),
    ("2023 No.473", "2023-12-27", range(2024, 2026), "appendix_2023_473_thresholds_2024_2026.docx", "https://legalinfo.mn/mn/detail?lawId=17047839492511"),
    ("2026 No.39", "2026-02-04", range(2026, 2029), "appendix_2026_39_thresholds_2026_2028.docx", "https://legalinfo.mn/mn/detail?lawId=17435366495272"),
]
# No.473 was set for 2024-2026 but was replaced by No.39 on 4 Feb 2026, so it covers 2024-2025 here.


def rows_docx(path):
    x = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
    out = []
    for r in re.findall(r"<w:tr[ >].*?</w:tr>", x, flags=re.S):
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
                 for c in re.findall(r"<w:tc[ >].*?</w:tc>", r, flags=re.S)]
        out.append(cells)
    return out


def rows_html(path):
    s = open(path, encoding="utf-8").read()
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)))
    t = re.sub(r"\s+", " ", t)
    t = t[t.find("Хоёрдугаар босго үзүүлэлт"):]
    return [[m[0], m[1], m[2], m[3], m[4]] for m in
            re.findall(r"(\d+)\. ([А-ЯӨҮЁа-яөүё\-]+) (Бүх сум|Бүх дүүрэг) (\d+)% (\d+)%", t)]


ALIAS = {("Говь-Алтай", "дарви"): "дарив"}   # resolution 'Дарви' = NSO 'Дарив' (code 18216); Khovd's Дарви is a different soum


def norm(s):
    s = s.lower().replace("ё", "е").replace(" сум", "").replace(" дүүрэг", "").replace("–", "-")
    return re.sub(r"[\s\-]", "", s)


def main():
    places = list(csv.DictReader(open(ROOT / "data/processed/places.csv", encoding="utf-8")))
    aimags = {norm(p["name_mn"]): p for p in places if p["level"] == "aimag"}
    soums = [p for p in places if p["level"] == "soum"]
    by_aimag = {}
    for s in soums:
        by_aimag.setdefault(s["aimag_code"], []).append(s)
    out, problems = [], []
    for res, date, years, fname, url in TABLES:
        rows = rows_docx(RAW / fname) if fname.endswith(".docx") else rows_html(RAW / fname)
        rows = [r for r in rows if r and re.match(r"^\d+\.?$", r[0].strip())]
        n_soum = 0
        for r in rows:
            aimag_mn, place_mn, t1, t2 = r[1], r[2], r[3].rstrip("%"), r[4].rstrip("%")
            a = aimags.get(norm(aimag_mn))
            if not a:
                problems.append(f"{res}: aimag not found: {aimag_mn}"); continue
            if place_mn.startswith("Бүх") or place_mn.startswith("Мал бүхий"):
                targets, scope = by_aimag[a["code"]], "aimag-wide"
            else:
                key = ALIAS.get((aimag_mn, norm(place_mn)), norm(place_mn))
                m = [s for s in by_aimag[a["code"]] if norm(s["name_mn"]) == key]
                if len(m) != 1:
                    problems.append(f"{res}: {aimag_mn} / {place_mn}: {len(m)} matches"); continue
                targets, scope = m, "soum"
            for s in targets:
                n_soum += 1
                for y in years:
                    out.append({"insurance_year": y, "soum_code": s["code"], "soum_name_en": s["name_en"],
                                "soum_name_mn": s["name_mn"], "aimag_code": a["code"], "aimag_name_en": a["name_en"],
                                "first_threshold_pct": t1, "second_threshold_pct": t2, "set_for": scope,
                                "name_in_resolution": f"{aimag_mn} / {place_mn}", "resolution": res,
                                "resolution_date": date, "source_url": url})
        print(f"{res}: {len(rows)} table rows -> {n_soum} soums x {len(years)} years")
    if problems:
        print("\n".join(problems)); sys.exit("unmatched rows - fix before using")
    keys = [(r["insurance_year"], r["soum_code"]) for r in out]
    assert len(keys) == len(set(keys)), "a soum got two thresholds in one year"
    path = ROOT / "data/processed/insurance_thresholds_2015_2028.csv"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(f"wrote {path.relative_to(ROOT)}: {len(out)} soum-years")


if __name__ == "__main__":
    main()
