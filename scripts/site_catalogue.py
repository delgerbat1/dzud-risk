"""Builds the 'everything in the database' list for the website (D59).
Reads data/processed/extra/_manifest.csv and outputs/extra_verification.csv,
copies each tidy table to site/data/extra/, and returns the HTML for the list.
Plain labels are written by hand here; years, levels and row counts come from the files."""
import csv, html, shutil, pathlib

GROUPS = [
 ("Deaths, births and losses", "Хорогдол, төл", [
  ("adult_losses_by_quarter_aimag", "Adult animals lost, by quarter", "Том малын зүй бус хорогдол, улирлаар"),
  ("young_survival_soum", "Young animals raised", "Бойжуулсан төл"),
  ("young_survival_by_quarter_aimag", "Young animals raised, by quarter", "Бойжуулсан төл, улирлаар"),
  ("survival_rate_per_100_females_aimag", "Young raised per 100 mothers", "100 эхээс бойжуулсан төл"),
  ("miscarriages_soum", "Pregnancies lost", "Хээл хаясан малын тоо"),
  ("barren_females_soum", "Females that did not give birth", "Сувайрсан малын тоо"),
  ("breeding_stock_soum", "Breeding females", "Хээлтэгч малын тоо")]),
 ("Herders and herds", "Малчид, сүрэг", [
  ("herdsmen_soum", "Herders", "Малчдын тоо"),
  ("livestock_owning_households_soum", "Households that own livestock", "Малтай өрхийн тоо"),
  ("herding_household_indicators_soum", "Herder households: members, sizes, assets", "Малчин өрхийн үзүүлэлтүүд"),
  ("herd_size_groups_aimag", "Households by herd size", "Малтай өрх, малын тооны бүлгээр"),
  ("yak_soum", "Yaks", "Сарлагийн тоо"),
  ("domestic_animals_soum", "Other domestic animals (pigs, poultry and more)", "Бусад тэжээвэр амьтад")]),
 ("Feed, water and land", "Тэжээл, ус, газар", [
  ("hay_and_fodder_aimag", "Hay prepared for winter", "Бэлтгэсэн өвс хадлан"),
  ("handmade_fodder_aimag", "Hand-made fodder prepared", "Бэлтгэсэн гар тэжээл"),
  ("sown_area_incl_fodder_crops_aimag", "Sown area, including fodder crops", "Тариалсан талбай, тэжээлийн ургамал"),
  ("wells_reservoirs_soum", "Wells, reservoirs and water points (every 3 years)", "Худаг, усан сан, уст цэг (3 жил тутам)"),
  ("agricultural_land_aimag", "Agricultural land, including pasture", "Хөдөө аж ахуйн газар, бэлчээр")]),
 ("Insurance", "Даатгал", [
  ("insurance_premiums_quarterly", "Insurance premiums collected, by quarter", "Даатгалын хураамжийн орлого, улирлаар"),
  ("insurance_compensation_quarterly", "Insurance claims paid, by quarter", "Даатгалын нөхөн төлбөр, улирлаар"),
  ("insurance_thresholds_2015_2028", "Official payout thresholds for every soum (government resolutions)", "Малын индексжүүлсэн даатгалын босго үзүүлэлт, сум бүрээр (Засгийн газрын тогтоол)")]),
 ("Weather stations and disasters", "Цаг уурын станц, гамшиг", [
  ("station_temperature_monthly", "Monthly air temperature", "Агаарын дундаж температур, сараар"),
  ("station_precipitation_monthly", "Monthly rain and snow", "Хур тунадасны нийлбэр, сараар"),
  ("station_snowstorm_days_monthly", "Snowstorm days per month", "Цасан шуургатай өдөр, сараар"),
  ("disasters_damages_monthly_national", "Disasters and damage, by month", "Гамшигт үзэгдэл, учирсан хохирол, сараар")]),
 ("Prices, theft and value", "Үнэ, хулгай, үнэлгээ", [
  ("livestock_product_prices_monthly_aimag", "Market prices of meat, milk, wool and cashmere", "Мал аж ахуйн бүтээгдэхүүний үнэ, сараар"),
  ("livestock_theft_aimag", "Livestock theft cases", "Мал хулгайлах гэмт хэрэг"),
  ("livestock_asset_account", "Livestock as a national asset (value account)", "Малын биет хөрөнгийн данс")]),
 ("History before 1993", "1993 оноос өмнөх түүх", [
  ("hist_livestock_by_aimag_1918_1992", "Livestock by aimag", "Малын тоо, аймгаар"),
  ("hist_young_reared_1933_1992", "Young animals raised", "Бойжуулсан төл"),
  ("hist_hay_fodder_1940_1992", "Hay harvested", "Хадсан өвс")]),
]

LEVEL = [("soum", "Soum", "Сум"), ("station", "Station", "Станц"), ("aimag", "Aimag", "Аймаг"),
         ("other/region", "Aimag", "Аймаг"), ("national", "National", "Улс")]


# tables we built from other public sources (not NSO): name -> (file, source link, source label EN, MN, years, level)
OTHER = {"insurance_thresholds_2015_2028": ("data/processed/insurance_thresholds_2015_2028.csv",
          "https://legalinfo.mn/mn/detail?lawId=17435366495272", "Resolutions", "Тогтоолууд", "2015", "2028", "soum")}


def finest(levels):
    for key, en, mn in LEVEL:
        if key in levels:
            return en, mn
    return levels, levels


def build(root, site):
    root, site = pathlib.Path(root), pathlib.Path(site)
    man = {r["name"]: r for r in csv.DictReader(open(root / "data/processed/extra/_manifest.csv", encoding="utf-8"))}
    checks = {r["name"]: r["checks"] for r in csv.DictReader(open(root / "outputs/extra_verification.csv", encoding="utf-8"))}
    ver = {r["name"]: r["status"] for r in csv.DictReader(open(root / "outputs/extra_verification.csv", encoding="utf-8"))}
    named = {n for _, _, items in GROUPS for n, _, _ in items} - set(OTHER)
    assert named == set(man), f"label list and manifest differ: {named ^ set(man)}"
    n_nso, rows_nso = len(man), sum(int(m["rows"]) for m in man.values())
    for name, (f, url, *_rest) in OTHER.items():
        n = sum(1 for _ in open(root / f, encoding="utf-8")) - 1
        man[name] = {"first_period": _rest[2], "last_period": _rest[3], "levels": _rest[4], "rows": str(n), "source_url": url}
        ver.setdefault(name, "consistent")
        checks[name] = ("Copied from the appendix tables of five government resolutions; every table row matched to an NSO soum "
                        "code (script 34). Re-running the payout formula with these thresholds gives ₮15.5bn for 2023/24 vs ₮16.8bn paid (script 35).")
    (site / "data/extra").mkdir(parents=True, exist_ok=True)
    e = html.escape
    out, total = [], 0
    for g_en, g_mn, items in GROUPS:
        out.append(f'<h3 class="cat-h" data-mn="{e(g_mn)}">{e(g_en)}</h3><ul class="cat">')
        for name, en, mn in items:
            m = man[name]
            src = root / OTHER[name][0] if name in OTHER else root / "data/processed/extra" / f"{name}.csv"
            shutil.copy(src, site / "data/extra" / f"{name}.csv")
            y0, y1 = m["first_period"][:4], m["last_period"][:4]
            lv_en, lv_mn = finest(m["levels"])
            rows = int(m["rows"]); total += rows
            st = ver[name]
            st_en = "Cross-checked" if st == "verified" else "Checked" if st == "consistent" else "Being checked"
            st_mn = "Тулгаж шалгасан" if st == "verified" else "Шалгасан" if st == "consistent" else "Шалгаж байна"
            kb = src.stat().st_size / 1e6
            out.append(
              f'<li><a class="cat-n" href="data/extra/{name}.csv" download data-mn="{e(mn)}">{e(en)}</a>'
              f'<span class="cat-y">{y0}–{y1}</span>'
              f'<span class="cat-l" data-mn="{lv_mn}">{lv_en}</span>'
              f'<span class="cat-r" data-mn="{rows:,} мөр">{rows:,} rows</span>'
              f'<span class="cat-s {st}" title="{e(checks[name][:400])}" data-mn="{st_mn}">{st_en}</span>'
              f'<span class="cat-f">{"&lt;0.1" if kb < 0.1 else f"{kb:.1f}"} MB</span>'
              + (f'<a class="cat-src" href="{e(m["source_url"])}" rel="noopener" data-mn="{OTHER[name][3]}">{OTHER[name][2]}</a>' if name in OTHER else
                 f'<a class="cat-src" href="{e(m["source_url"])}" rel="noopener" data-mn="ҮСХ-ны хүснэгт">NSO table</a>')
              + '</li>')
        out.append("</ul>")
    return "\n".join(out), n_nso, rows_nso
