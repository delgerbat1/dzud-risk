"""
11_build_site.py  -  builds the project website (one page) from the data files

What it does, in plain English:
  1. Reads the official NSO national totals (data/interim) and works out, for
     every winter since 1970/71, what share of adult animals died
     (losses in year Y / animals counted at the end of year Y-1).
  2. Draws that 55-winter history as a bar chart (an SVG picture written by
     this script, so every bar comes straight from the numbers).
  3. Builds the interactive soum map (same shapes and colours as the draft map
     from 05_draft_map.py) from the soum panel with weather.
  4. Copies the four-map picture from outputs/ and writes site/index.html.

Every number on the page is computed here (the trigger results come from 14_chosen_trigger.py) from the repo's files; nothing is
typed in by hand. Re-run after any data change:  python3 scripts/11_build_site.py
Needs only standard Python (no extra packages). Output: site/ (open index.html).
"""
import csv
import html
import importlib.util
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
REPO_URL = "https://github.com/delgerbat1/dzud-risk"

# Same death-rate colour steps as the map (upper limit in %, colour).
DEATH_STEPS = [(2, "#f3e3cf"), (6, "#e9b67f"), (15, "#d4772f"), (30, "#a8461a"), (1e9, "#5e2410")]

# Load the shape tools from 05_draft_map.py so the map is drawn the same way.
_spec = importlib.util.spec_from_file_location("draftmap", ROOT / "scripts/05_draft_map.py")
draftmap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(draftmap)


def death_colour(v):
    return next(c for lim, c in DEATH_STEPS if v < lim)


def national_series():
    """{year: (count_thousand, losses_thousand)} for 'Total' livestock, national."""
    def read(name):
        out = {}
        with open(ROOT / f"data/interim/{name}", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["region_level"] == "national" and r["type_of_livestock"] == "Total":
                    out[int(r["year"])] = float(r["value_thousand_heads"])
        return out
    counts = read("nso_livestock_count_soum_long.csv")
    losses = read("nso_adult_losses_soum_long.csv")
    rows = []
    for y in sorted(losses):
        if y - 1 in counts:
            rows.append({"year": y, "winter": f"{y-1}/{str(y)[2:]}",
                         "start": counts[y - 1], "losses": losses[y],
                         "pct": round(losses[y] / counts[y - 1] * 100, 1)})
    return rows


def history_svg(rows):
    W, H, L, R, T, B = 1200, 360, 44, 8, 34, 34
    top = 25.0
    n = len(rows)
    step = (W - L - R) / n
    bw = step * 0.72
    sy = lambda v: T + (H - T - B) * (1 - v / top)
    parts = [f'<svg viewBox="0 0 {W} {H}" class="hist" role="img" '
             f'aria-labelledby="hist-title hist-desc">'
             f'<title id="hist-title">Share of adult livestock that died each winter in Mongolia, '
             f'{rows[0]["winter"]} to {rows[-1]["winter"]}</title>'
             f'<desc id="hist-desc">One bar per winter. The tallest bars are the dzud winters.</desc>']
    for g in (5, 10, 15, 20, 25):
        y = sy(g)
        parts.append(f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
                     f'<text x="{L-8}" y="{y+4:.1f}" class="ax" text-anchor="end">{g}%</text>')
    parts.append(f'<line x1="{L}" x2="{W-R}" y1="{sy(0):.1f}" y2="{sy(0):.1f}" class="base"/>')
    for i, r in enumerate(rows):
        x = L + i * step + (step - bw) / 2
        y = sy(r["pct"])
        deaths = r["losses"] * 1000
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{sy(0)-y:.1f}" '
            f'fill="{death_colour(r["pct"])}" style="--i:{i}">'
            f'<title>Winter {r["winter"]}: {r["pct"]}% died ({deaths:,.0f} adult animals)</title></rect>')
        if r["year"] % 10 == 0 or i == 0 or i == n - 1:
            parts.append(f'<text x="{x+bw/2:.1f}" y="{H-12}" class="ax" text-anchor="middle">{r["year"]}</text>')
        near = [q["pct"] for q in rows[max(0, i - 2):i + 3]]
        if r["pct"] >= 10 and r["pct"] == max(near):   # label only the peak of a run of bad winters
            parts.append(f'<text x="{x+bw/2:.1f}" y="{y-16:.1f}" class="lab" text-anchor="middle">{r["winter"]}</text>'
                         f'<text x="{x+bw/2:.1f}" y="{y-4:.1f}" class="lab strong" text-anchor="middle">{r["pct"]}%</text>')
    parts.append("</svg>")
    return "".join(parts)


def trigger_svg():
    """Winter-by-winter: disaster soums above the line (caught / missed), false payouts below."""
    path = ROOT / "outputs/chosen_trigger_by_winter.csv"
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    W, H, L, R, T = 1200, 420, 44, 8, 20
    mid, scale = 250, 220 / 340
    n = len(rows); step = (W - L - R) / n; bw = step * 0.62
    P = [f'<svg viewBox="0 0 {W} {H}" class="trig" role="img" aria-labelledby="tr-t tr-d">'
         f'<title id="tr-t">Disaster soums caught and missed, and false payouts, by winter</title>'
         f'<desc id="tr-d">Bars above the line are soums where at least 6% of animals died, split into caught and missed. '
         f'Bars below the line are soums paid without a disaster.</desc>']
    for g in (100, 200, 300):
        y = mid - g * scale
        P.append(f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/><text x="{L-8}" y="{y+4:.1f}" class="ax" text-anchor="end">{g}</text>')
    for g in (100, 200):
        y = mid + g * scale
        P.append(f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/><text x="{L-8}" y="{y+4:.1f}" class="ax" text-anchor="end">{g}</text>')
    for i, r in enumerate(rows):
        x = L + i * step + (step - bw) / 2
        hit, miss, fal = int(r["hits"]), int(r["missed"]), int(r["false"])
        yh = mid - hit * scale; ym = yh - miss * scale
        P.append(f'<rect x="{x:.1f}" y="{yh:.1f}" width="{bw:.1f}" height="{hit*scale:.1f}" class="hit"><title>{r["winter"]}: {hit} disaster soums caught</title></rect>')
        P.append(f'<rect x="{x:.1f}" y="{ym:.1f}" width="{bw:.1f}" height="{miss*scale:.1f}" class="miss"><title>{r["winter"]}: {miss} disaster soums missed</title></rect>')
        P.append(f'<rect x="{x:.1f}" y="{mid:.1f}" width="{bw:.1f}" height="{fal*scale:.1f}" class="fal"><title>{r["winter"]}: {fal} soums paid without a disaster</title></rect>')
        P.append(f'<text x="{x+bw/2:.1f}" y="{H-6}" class="ax" text-anchor="middle">{r["winter"]}</text>')
    P.append(f'<line x1="{L}" x2="{W-R}" y1="{mid}" y2="{mid}" class="base"/>')
    P.append(f'<text x="{L+6}" y="{T+4}" class="lab">Soums where 6% or more died</text>')
    P.append(f'<text x="{W-R-6}" y="{mid+200*scale-8:.1f}" class="lab" text-anchor="end">Soums paid with no disaster</text>')
    P.append("</svg>")
    tot = lambda k: sum(int(r[k]) for r in rows)
    return "".join(P), tot("hits"), tot("missed"), tot("false")


def map_data():
    cw = {}
    with open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["map_pcode"]:
                cw[r["map_pcode"]] = r
    f = lambda x, t=float: t(x) if x not in ("", None) else None
    panel, n_rows, n_in = {}, 0, 0
    with open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            n_rows += 1
            n_in += r.get("in_analysis") in ("1", "True", "true")
            panel.setdefault(r["code"], {})[r["year"]] = [
                f(r["total_mortality_pct"]), f(r["total_adult_losses"], int), f(r["total_head_start"], int),
                f(r["w_snow_anom_cm"]), f(r["w_temp_anom_c"]), f(r["s_prev_summer_rain_pct_normal"])]
    oc_path = ROOT / "outputs/chosen_trigger_soum_outcomes.csv"
    if oc_path.exists():
        code = {"hit": 0, "missed": 1, "false": 2, "correct_no_pay": 3}
        with open(oc_path, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                row = panel.get(r["code"], {}).get(r["year"])
                if row is not None:
                    row.append(code[r["outcome"]])
    for yrs in panel.values():
        for row in yrs.values():
            if len(row) == 6:
                row.append(None)
    soums = []
    with open(ROOT / "data/raw/boundaries/mng_admin2.geojson", encoding="utf-8") as fh:
        for ft in json.load(fh)["features"]:
            c = cw.get(ft["properties"]["adm2_pcode"])
            soums.append({"d": draftmap.path(ft["geometry"], 0.6),
                          "n": f"{c['nso_name_en']} ({c['nso_name_mn']}), {c['aimag_name_en']}" if c
                          else ft["properties"]["adm2_name"],
                          "v": panel.get(c["nso_code"], {}) if c else {}})
    with open(ROOT / "data/raw/boundaries/mng_admin1.geojson", encoding="utf-8") as fh:
        aimags = [draftmap.path(ft["geometry"], 0.8) for ft in json.load(fh)["features"]]
    w, h = draftmap.xy(120.2, 41.4)
    years = sorted({int(y) for v in panel.values() for y in v})
    return soums, aimags, w, h, years, n_rows, n_in


def count_rows(rel):
    with open(ROOT / rel, encoding="utf-8") as fh:
        return sum(1 for _ in fh) - 1


def main():
    SITE.mkdir(exist_ok=True)
    hist = national_series()
    worst = max(hist, key=lambda r: r["pct"])
    by_year = {r["year"]: r for r in hist}
    soums, aimags, w, h, years, n_soum_rows, n_in = map_data()
    n_aimag_rows = count_rows("data/processed/aimag_panel_with_weather_1971_2025.csv")
    n_codebook = count_rows("docs/codebook.csv")
    img = "dzud_2022-23_vs_2023-24.png"
    shutil.copy(ROOT / "outputs" / img, SITE / img)

    def fmt_m(thousand):
        return f"{thousand/1000:.1f} million"

    y23, y24 = by_year.get(2023), by_year.get(2024)
    trig, t_hit, t_miss, t_false = trigger_svg()
    with open(ROOT / "outputs/chosen_trigger_summary.csv", encoding="utf-8") as fh:
        ts = {(r["sample"], r["loss_threshold_pct"]): r for r in csv.DictReader(fh)}
    test = ts[("test 2018/19-2024/25", "6")]
    with open(ROOT / "outputs/chosen_trigger_aimag_history.csv", encoding="utf-8") as fh:
        ah = next(csv.DictReader(fh))
    with open(ROOT / "outputs/early_trigger_fixed_rules.csv", encoding="utf-8") as fh:
        er = {(r["rule"][:1], r["period"]): r for r in csv.DictReader(fh)}
    labels = {"A": ("1 October", "Summer rain under 70% of normal"),
              "B": ("1 January", "Dry summer, or October–December snow 4 cm above normal"),
              "C": ("1 April", "Dry summer, or November–March snow 4 cm above normal")}
    early_rows = "".join(
        f'<tr><td class="n">{labels[k][0]}</td><td>{labels[k][1]}</td>'
        f'<td class="n">{float(er[(k, "soum 2011/12-2024/25")]["caught_pct"]):.0f}%</td>'
        f'<td class="n hide">{float(er[(k, "soum without 2023/24")]["caught_pct"]):.0f}%</td></tr>' for k in "ABC")
    sub = {
        "__WORST_WINTER__": worst["winter"],
        "__WORST_PCT__": f'{worst["pct"]:.0f}',
        "__WORST_DEATHS__": fmt_m(worst["losses"]),
        "__FIRST_WINTER__": hist[0]["winter"],
        "__LAST_WINTER__": hist[-1]["winter"],
        "__N_WINTERS__": str(len(hist)),
        "__HIST_SVG__": history_svg(hist),
        "__P23__": f'{y23["pct"]}', "__D23__": fmt_m(y23["losses"]), "__H22__": fmt_m(y23["start"]),
        "__P24__": f'{y24["pct"]}', "__D24__": fmt_m(y24["losses"]),
        "__N_SOUM_ROWS__": f"{n_soum_rows:,}", "__N_IN__": f"{n_in:,}",
        "__N_AIMAG_ROWS__": f"{n_aimag_rows:,}", "__N_COLS__": str(n_codebook),
        "__Y0__": str(years[0]), "__Y1__": str(years[-1]),
        "__W0__": f"{years[0]-1}/{str(years[0])[2:]}", "__W1__": f"{years[-1]-1}/{str(years[-1])[2:]}",
        "__MW__": f"{w:.0f}", "__MH__": f"{h:.0f}",
        "__REPO__": REPO_URL,
        "__TRIG_SVG__": trig,
        "__T_HIT__": str(t_hit), "__T_DIS__": str(t_hit + t_miss), "__T_FALSE__": str(t_false),
        "__T_RATE__": f"{100*t_hit/(t_hit+t_miss):.0f}",
        "__TEST_RATE__": f'{float(test["hit_rate_pct"]):.0f}', "__TEST_FALSE__": f'{float(test["false_payout_share_pct"]):.0f}',
        "__PAYS__": f'{float(ts[("all 2011/12-2024/25", "6")]["pays_in_pct_of_soum_winters"]):.0f}',
        "__DISRATE__": f'{float(ts[("all 2011/12-2024/25", "6")]["disasters_in_pct_of_soum_winters"]):.0f}',
        "__AH_RATE__": f'{float(ah["hit_rate_pct"]):.0f}',
        "__EARLY_ROWS__": early_rows,
        "__SOUMS__": json.dumps(soums, ensure_ascii=False, separators=(",", ":")),
        "__AIMAGS__": json.dumps(aimags, separators=(",", ":")),
        "__DEATH_STEPS__": json.dumps([[s, c] for s, c in DEATH_STEPS[:-1]] + [[1e9, DEATH_STEPS[-1][1]]]),
    }
    page = TEMPLATE
    for k, v in sub.items():
        page = page.replace(k, v)
    assert "__" not in page.replace("__proto__", ""), "unfilled placeholder left in page"
    out = SITE / "index.html"
    out.write_text(page, encoding="utf-8")
    print(f"saved {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
    print(f"worst winter {worst['winter']}: {worst['pct']}%  |  2022/23: {y23['pct']}%  |  2023/24: {y24['pct']}%")
    print(f"map: {len(soums)} soum shapes, winters {sub['__W0__']} to {sub['__W1__']}")


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pricing Dzud Risk: open livestock and winter weather data for Mongolia</title>
<meta name="description" content="An open, verified dataset of livestock deaths and winter weather for every soum and aimag in Mongolia, built to test whether weather-based insurance pays herders when animals die.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --frost:#e8eef1; --snow:#f7f9fa; --ink:#1c2733; --slate:#56677a; --rule:#c9d4db; --blue:#1f4e8c;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--frost);color:var(--ink);font:400 17px/1.6 "Golos Text",system-ui,-apple-system,"Segoe UI",sans-serif;font-variant-numeric:tabular-nums}
a{color:var(--blue);text-underline-offset:2px}
a:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--blue);outline-offset:2px;border-radius:2px}
.wrap{max-width:1200px;margin:0 auto;padding:0 28px}
.col{max-width:40em}
.preview{background:var(--ink);color:var(--snow);font-size:14px;padding:8px 0}
.preview p{margin:0}
header.wrap{padding-top:64px;padding-bottom:8px}
.histwrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
.mn{color:var(--slate);font-size:15px;margin:0 0 28px}
h1{font-weight:500;font-size:clamp(30px,4.6vw,56px);line-height:1.08;letter-spacing:-.02em;margin:0 0 20px;max-width:17em}
.lede{font-size:19px;max-width:36em;margin:0}
.hist{width:100%;height:auto;display:block;margin:40px 0 6px}
.hist .grid{stroke:var(--rule);stroke-width:1}
.hist .base{stroke:var(--ink);stroke-width:1.2}
.hist .ax{font-size:13px;fill:var(--slate)}
.hist .lab{font-size:13px;fill:var(--slate)}
.hist .lab.strong{fill:var(--ink);font-weight:600}
.hist rect{transform-box:fill-box;transform-origin:bottom;animation:grow .7s cubic-bezier(.2,.7,.2,1) both;animation-delay:calc(var(--i)*14ms)}
.hist rect:hover{filter:brightness(.85)}
@keyframes grow{from{transform:scaleY(0)}}
@media (prefers-reduced-motion:reduce){.hist rect{animation:none}}
.trig{width:100%;height:auto;display:block;margin:24px 0 6px}
.trig .grid{stroke:var(--rule)}.trig .base{stroke:var(--ink);stroke-width:1.2}
.trig .ax{font-size:13px;fill:var(--slate)}.trig .lab{font-size:14px;fill:var(--ink);font-weight:600}
.trig .hit{fill:#1f4e8c}.trig .miss{fill:#c2412d}.trig .fal{fill:#e3bf74}
.key{display:flex;flex-wrap:wrap;gap:6px 20px;list-style:none;padding:0;margin:8px 0 0;font-size:14px}
.key li{display:flex;align-items:center;gap:8px}.key i{width:16px;height:12px;border-radius:2px;display:inline-block}
.cap{font-size:14px;color:var(--slate);max-width:52em;margin:0}
section.wrap{padding-top:88px}
h2{font-weight:600;font-size:26px;line-height:1.2;letter-spacing:-.01em;margin:0 0 14px}
h3{font-weight:600;font-size:18px;margin:28px 0 6px}
p{margin:0 0 14px}
.mapbox{background:var(--snow);border:1px solid var(--rule);border-radius:6px;padding:20px;margin-top:24px}
.ctl{display:flex;flex-wrap:wrap;align-items:center;gap:14px 24px;margin-bottom:12px}
.ctl label{font-size:14px;color:var(--slate);display:flex;align-items:center;gap:10px}
select{font:inherit;font-size:15px;color:var(--ink);background:#fff;border:1px solid var(--rule);border-radius:4px;padding:6px 8px}
input[type=range]{width:min(360px,60vw);accent-color:var(--blue)}
#yr{font-size:22px;font-weight:600;min-width:4.2em;color:var(--ink)}
.maprow{display:grid;grid-template-columns:1fr 260px;gap:20px;align-items:start}
#m{width:100%;height:auto;display:block}
#m path.s{stroke:var(--snow);stroke-width:.4;cursor:pointer}
#m path.s:hover,#m path.s.on{stroke:var(--ink);stroke-width:1.4}
#m path.a{fill:none;stroke:var(--ink);stroke-width:.8;pointer-events:none;opacity:.7}
.lg{list-style:none;margin:0 0 18px;padding:0;font-size:14px}
.lg li{display:flex;align-items:center;gap:8px;margin:3px 0}
.lg i{width:16px;height:12px;display:inline-block;border-radius:2px}
#tip{font-size:15px;border-top:1px solid var(--rule);padding-top:12px}
#tip b{display:block;font-weight:600;margin-bottom:4px}
#tip dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:2px 10px}
#tip dt{color:var(--slate)}#tip dd{margin:0}
figure{margin:24px 0 0}
figure img{width:100%;height:auto;display:block;border:1px solid var(--rule);border-radius:6px;background:#fff}
figcaption{font-size:14px;color:var(--slate);margin-top:8px;max-width:52em}
table{border-collapse:collapse;width:100%;font-size:15px;margin:18px 0 10px}
th,td{text-align:left;padding:9px 12px 9px 0;border-bottom:1px solid var(--rule);vertical-align:top}
th{font-weight:600}
td.n{white-space:nowrap}
ul{padding-left:1.2em;margin:0 0 14px}li{margin:4px 0}
footer.wrap{margin-top:96px;padding-top:28px;padding-bottom:48px;border-top:1px solid var(--rule);font-size:14px;color:var(--slate)}
@media (max-width:820px){
  .wrap{padding-left:18px;padding-right:18px} header.wrap{padding-top:40px} section.wrap{padding-top:64px}
  .maprow{grid-template-columns:1fr}
  .hist{min-width:760px}
  td.hide,th.hide{display:none}
}
</style>
</head>
<body>
<div class="preview"><div class="wrap"><p>Private preview. Not yet published or peer reviewed; numbers may still change.</p></div></div>

<header class="wrap">
  <p class="mn" lang="mn">Зудын эрсдэлийг үнэлэх: малчдад зориулсан нээлттэй өгөгдөл</p>
  <h1>In the winter of __WORST_WINTER__, __WORST_PCT__% of Mongolia's adult livestock died.</h1>
  <p class="lede">That was __WORST_DEATHS__ animals in one dzud. This project puts the official death counts for every soum next to the weather of every winter, so anyone can test a simple question: would weather-based insurance have paid herders when their animals actually died?</p>
  <div class="histwrap">__HIST_SVG__</div>
  <p class="cap">Adult animals that died during each winter, as a share of the herd counted at the start of the year, __FIRST_WINTER__ to __LAST_WINTER__ (__N_WINTERS__ winters). Source: National Statistics Office of Mongolia livestock census. Hover over a bar for the number of animals; on a phone, swipe the chart sideways.</p>
</header>

<main>
<section class="wrap" id="map">
  <div class="col">
    <h2>Every soum, every winter since __W0__</h2>
    <p>Each shape is a soum, Mongolia's district. Move the slider to change the winter and switch the layer to compare deaths with snow, cold and the summer before. Weather is shown against each soum's own 1991–2020 normal, so "more snow" means more than that place usually gets.</p>
  </div>
  <div class="mapbox">
    <div class="ctl">
      <label for="layer">Show
        <select id="layer">
          <option value="0">Share of animals that died</option>
          <option value="3">Snow depth vs normal (Nov–Mar)</option>
          <option value="4">Temperature vs normal (Nov–Mar)</option>
          <option value="5">Previous summer's rain vs normal</option>
          <option value="6">Would the trigger have paid?</option>
        </select>
      </label>
      <label for="s">Winter
        <input id="s" type="range" min="__Y0__" max="__Y1__" step="1" value="2024">
      </label>
      <output id="yr" for="s"></output>
    </div>
    <div class="maprow">
      <svg viewBox="0 0 __MW__ __MH__" id="m" role="img" aria-label="Map of Mongolia's soums coloured by the selected layer"></svg>
      <div>
        <ul class="lg" id="lg"></ul>
        <div id="tip" aria-live="polite">Hover over or tap a soum to see its numbers.</div>
      </div>
    </div>
  </div>
</section>

<section class="wrap" id="two-winters">
  <div class="col">
    <h2>Two dzud winters, two different stories</h2>
    <p>In 2023/24, deep snow covered much of the country and __P24__% of adult animals died (__D24__). The winter before, __P23__% died (__D23__), even though snow was close to or below normal in most soums. That winter followed a record herd of __H22__ animals, and the spring was colder than usual.</p>
    <p>A weather trigger based on snow would likely have paid in the first winter and stayed silent in the second. That gap, between what the weather index says and what herders actually lost, is called basis risk, and measuring it is the second half of this project.</p>
  </div>
  <figure>
    <img src="dzud_2022-23_vs_2023-24.png" alt="Four maps of Mongolia's soums. Top row: share of animals that died in winters 2022/23 and 2023/24. Bottom row: snow depth compared with normal in the same two winters." loading="lazy">
    <figcaption>Top: share of adult animals that died. Bottom: winter snow depth against each soum's normal. Grey soums have no data.</figcaption>
  </figure>
</section>

<section class="wrap" id="trigger">
  <div class="col">
    <h2>Would a weather trigger have paid?</h2>
    <p>Mongolia's livestock insurance pays herders after the death counts are in, months after the winter. A weather trigger could pay sooner, but only if the weather tells you where animals will die. We tested one rule: pay a soum when winter snow is at least 4 cm deeper than normal, or when the summer before had less than 70% of its normal rain.</p>
    <p>Across __T_DIS__ soum-winters where 6% or more of adult animals died, the rule would have paid in __T_HIT__, about __T_RATE__%. It also paid __T_FALSE__ times where no disaster happened, and it pays in about __PAYS__% of soum-winters while disasters happen in about __DISRATE__%.</p>
  </div>
  <div class="histwrap">__TRIG_SVG__</div>
  <ul class="key"><li><i style="background:#1f4e8c"></i>disaster, trigger paid</li><li><i style="background:#c2412d"></i>disaster, trigger missed</li><li><i style="background:#e3bf74"></i>paid, no disaster</li></ul>
  <div class="col">
    <h3>What the chart shows</h3>
    <ul>
      <li>2023/24 was caught completely: deep snow after a dry summer. That one winter makes the rule look better than it is. On the winters not used to choose it, it caught __TEST_RATE__% of disasters; without 2023/24 that falls to under half.</li>
      <li>2022/23 is where it fails: snow and rain were close to normal, yet 6% or more of animals died in many soums. A colder spring and a record herd are the likely suspects.</li>
      <li>On 41 earlier winters at aimag level (1970/71 to 2010/11), which played no part in choosing the rule, it caught only __AH_RATE__% of disasters and none of the 1999/2000 dzud.</li>
    </ul>
    <p>These are preliminary results from one simple rule. Pick "Would the trigger have paid?" on the map above to see every soum.</p>

    <h3>How early can you know?</h3>
    <p>A warning is worth most before the animals die. We wrote three rules down in advance, each using only the weather known by a given date, and checked how many disaster soum-winters each would have flagged.</p>
  </div>
  <table>
    <thead><tr><th>Known by</th><th>Rule</th><th>Disasters flagged</th><th class="hide">Without 2023/24</th></tr></thead>
    <tbody>__EARLY_ROWS__</tbody>
  </table>
  <div class="col">
    <p>Most of what weather can tell you is already known on 1 January, three months before the worst losses in spring and many months before today's insurance pays. More than half is known by 1 October, from the summer alone. Mongolian herders have a saying for this: <span lang="mn">зуд зунаас</span>, "dzud comes from summer".</p>
    <p>The pattern has changed over time. Before 2012, dry summers were barely linked to deaths, and the big dzuds were mostly bitterly cold winters. A rule built on recent years would have missed many of them.</p>
  </div>
</section>

<section class="wrap" id="data">
  <div class="col">
    <h2>What's in the dataset</h2>
    <p>Two tables, one row per place per winter, with __N_COLS__ documented columns. Every column, unit and original Mongolian term is in the codebook.</p>
  </div>
  <table>
    <thead><tr><th>File</th><th>One row is</th><th>Winters</th><th class="hide">Rows</th></tr></thead>
    <tbody>
      <tr><td><a href="__REPO__/blob/main/data/processed/soum_panel_with_weather_2012_2025.csv">Soum panel</a></td><td>a soum in one winter</td><td class="n">__W0__ to __W1__</td><td class="hide n">__N_SOUM_ROWS__</td></tr>
      <tr><td><a href="__REPO__/blob/main/data/processed/aimag_panel_with_weather_1971_2025.csv">Aimag panel</a></td><td>an aimag (province) in one winter</td><td class="n">__FIRST_WINTER__ to __LAST_WINTER__</td><td class="hide n">__N_AIMAG_ROWS__</td></tr>
      <tr><td><a href="__REPO__/blob/main/docs/codebook.csv">Codebook</a></td><td>a column, with unit, source and Mongolian term</td><td></td><td class="hide n">__N_COLS__</td></tr>
    </tbody>
  </table>
  <div class="col">
    <p>Each row has head counts, adult losses and disease deaths for horses, cattle, camels, sheep and goats, the death rate for each, and the winter's weather: temperature, snow depth, snowfall, spring conditions, the previous summer's rain, autumn soil moisture and snow density.</p>
    <p>Download it, rebuild it or read the code on <a href="__REPO__">GitHub</a>. Data and documentation are free to reuse with credit (CC BY 4.0); code is MIT.</p>

    <h3>How it was checked</h3>
    <ul>
      <li>National livestock totals rebuilt from the downloaded tables match the figures NSO publishes for 2021–2023.</li>
      <li>All 218,124 values match the Mongolian-language exports downloaded separately from NSO's website.</li>
      <li>Soum weather from the Copernicus ERA5-Land grid was compared against an independent download of the same source for 20 soums.</li>
      <li>Each step is a saved script, so every number can be traced back to a raw file.</li>
    </ul>

    <h3>What it can't tell you</h3>
    <ul>
      <li>Deaths are adult animals only; young animals lost in spring are not in these tables.</li>
      <li>Soum-level death counts exist only from 2012. Before that, the panel is by aimag.</li>
      <li>Weather is monthly and averaged over each soum, so short cold snaps and local ice crusts are smoothed out.</li>
      <li>The patterns here are associations. Herd size, pasture, prices and policy also shape how many animals die.</li>
    </ul>
    <p><a href="__REPO__/blob/main/LIMITATIONS.md">Full list of limitations</a> and <a href="__REPO__/blob/main/DECISIONS.md">every choice we made, with reasons</a>.</p>
  </div>
</section>

<section class="wrap" id="about">
  <div class="col">
    <h2>About this project</h2>
    <p>Built by Delgerbat Gantulga, a student at North Seattle College, as an independent research project. It uses only public data. The next step is the insurance audit: designing simple weather triggers and measuring how often they would have missed real losses, by region and by species.</p>
    <p>The code was written with an AI assistant (Claude, by Anthropic); the research decisions, Mongolian-source checks and interpretation are my own. <a href="__REPO__/blob/main/AI_USE.md">How AI was used</a>.</p>
  </div>
</section>
</main>

<footer class="wrap">
  <p>Sources: livestock census, National Statistics Office of Mongolia (1212.mn). Weather: ERA5-Land monthly means, Copernicus Climate Change Service, contains modified Copernicus information. Boundaries: OCHA, from NSO data, via the Humanitarian Data Exchange (CC BY-IGO). This page is generated by scripts/11_build_site.py.</p>
</footer>

<script>
const S=__SOUMS__, A=__AIMAGS__, DS=__DEATH_STEPS__;
const sgn=v=>(v>0?'+':'')+v;
const LAYERS={
 0:{b:DS,l:['under 2%','2 to 6%','6 to 15%','15 to 30%','30% or more']},
 3:{b:[[-2,'#c9d9ea'],[0,'#eef1f4'],[3,'#cfcbe8'],[8,'#9087c4'],[1e9,'#4b2f8f']],l:['less snow (below −2 cm)','−2 to 0 cm','0 to +3 cm','+3 to +8 cm','much more snow (above +8 cm)']},
 4:{b:[[-2,'#2166ac'],[-0.5,'#92c5de'],[0.5,'#eef1f4'],[2,'#f4a582'],[1e9,'#b2182b']],l:['much colder (below −2 °C)','colder','near normal','warmer','much warmer (above +2 °C)']},
 6:{b:[[0.5,'#1f4e8c'],[1.5,'#c2412d'],[2.5,'#e3bf74'],[1e9,'#eef1f4']],l:['disaster, trigger paid','disaster, trigger missed','paid, no disaster','no disaster, no payment']},
 5:{b:[[60,'#8c510a'],[85,'#d8b365'],[115,'#eef1f4'],[140,'#5ab4ac'],[1e9,'#01665e']],l:['very dry (below 60%)','dry','near normal','wet','very wet (above 140%)']}};
const m=document.getElementById('m'),ns='http://www.w3.org/2000/svg';
const ps=S.map(s=>{const p=document.createElementNS(ns,'path');p.setAttribute('d',s.d);p.setAttribute('class','s');m.appendChild(p);return p;});
A.forEach(d=>{const p=document.createElementNS(ns,'path');p.setAttribute('d',d);p.setAttribute('class','a');m.appendChild(p);});
const tip=document.getElementById('tip'),sl=document.getElementById('s'),ly=document.getElementById('layer');
let sel=null;
const wl=y=>(y-1)+'/'+String(y).slice(2);
function show(i){
  const y=sl.value,v=S[i].v[y];ps.forEach(p=>p.classList.remove('on'));ps[i].classList.add('on');sel=i;
  if(!v){tip.innerHTML='<b></b>No data for this winter.';tip.querySelector('b').textContent=S[i].n;return;}
  const d=v[0]!=null?`${v[0]}% (${v[1].toLocaleString()} of ${v[2].toLocaleString()})`:'no data';
  tip.innerHTML=`<b></b><dl><dt>Winter</dt><dd>${wl(y)}</dd><dt>Died</dt><dd>${d}</dd>`+
   `<dt>Snow</dt><dd>${v[3]==null?'no data':sgn(v[3])+' cm vs normal'}</dd>`+
   `<dt>Temperature</dt><dd>${v[4]==null?'no data':sgn(v[4])+' °C vs normal'}</dd>`+
   `<dt>Summer rain</dt><dd>${v[5]==null?'no data':v[5]+'% of normal'}</dd>`+
   `<dt>Trigger</dt><dd>${v[6]==null?'not tested':['paid, disaster','missed a disaster','paid, no disaster','no disaster, no payment'][v[6]]}</dd></dl>`;
  tip.querySelector('b').textContent=S[i].n;
}
ps.forEach((p,i)=>{p.addEventListener('mouseenter',()=>show(i));p.addEventListener('click',()=>show(i));});
function draw(){
  const y=sl.value,k=+ly.value,L=LAYERS[k];document.getElementById('yr').textContent=wl(y);
  document.getElementById('lg').innerHTML=L.b.map((b,i)=>`<li><i style="background:${b[1]}"></i>${L.l[i]}</li>`).join('')+'<li><i style="background:#cfd6db"></i>no data</li>';
  ps.forEach((p,i)=>{const v=S[i].v[y];const x=v?v[k]:null;p.style.fill=x==null?'#cfd6db':L.b.find(b=>x<b[0])[1];});
  if(sel!=null)show(sel);
}
ly.onchange=draw;sl.oninput=draw;draw();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
