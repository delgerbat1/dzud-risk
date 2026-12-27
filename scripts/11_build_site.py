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
  4. Adds the insurance chapter: households insured each year, what was paid in 2024, and our
     check of the payout formula (data from 20_insurance_uptake.py).
  5. Writes site/index.html.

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
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

# Same death-rate colour steps as the map (upper limit in %, colour).
# Colours are theme variables (--d0..--d4) defined for both the dark and the light theme in the page (D54).
DEATH_STEPS = [(2, "var(--d0)"), (6, "var(--d1)"), (15, "var(--d2)"), (30, "var(--d3)"), (1e9, "var(--d4)")]

# Load the shape tools from 05_draft_map.py so the map is drawn the same way.
_spec = importlib.util.spec_from_file_location("draftmap", ROOT / "scripts/05_draft_map.py")
draftmap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(draftmap)


def wmn_(winter):          # "2009/10" -> "2009-2010" (Mongolian style)
    a = int(winter[:4])
    return f"{a}-{a+1}"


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
             f'<title id="hist-title" data-mn="Монгол оронд өвөл бүр хорогдсон том малын хувь, {wmn_(rows[0]["winter"])} – {wmn_(rows[-1]["winter"])}">Share of adult livestock that died each winter in Mongolia, '
             f'{rows[0]["winter"]} to {rows[-1]["winter"]}</title>'
             f'<desc id="hist-desc" data-mn="Нэг багана = нэг өвөл. Хамгийн өндөр баганууд нь зудын өвлүүд.">One bar per winter. The tallest bars are the dzud winters.</desc>']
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
            f'style="fill:{death_colour(r["pct"])};--i:{i}" tabindex="-1" '
            f'data-tip="Winter {r["winter"]}|{r["pct"]}% of adult animals died|{deaths:,.0f} animals" '
            f'data-tip-mn="{r["year"]-1}-{r["year"]} оны өвөл|Том малын {r["pct"]}% хорогдсон|{deaths:,.0f} толгой" '
            f'aria-label="Winter {r["winter"]}: {r["pct"]}% died, {deaths:,.0f} animals"/>')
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
         f'<title id="tr-t" data-mn="Өвөл бүрээр: илрүүлсэн ба алгассан зудтай сум, дэмий төлбөр">Disaster soums caught and missed, and false payouts, by winter</title>'
         f'<desc id="tr-d" data-mn="Шугамын дээрх багана: мал 6-аас дээш хувиар хорогдсон сум (илрүүлсэн, алгассан). Шугамын доорх: хорогдол бага байхад төлсөн сум.">Bars above the line are soums where at least 6% of animals died, split into caught and missed. '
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
        P.append(f'<rect x="{x:.1f}" y="{yh:.1f}" width="{bw:.1f}" height="{hit*scale:.1f}" class="hit" data-tip-mn="{int(r["year"])-1}-{r["year"]} оны өвөл|Хорогдол их, дүрэм төлбөр олгосон: {hit} сум" data-tip="Winter {r["winter"]}|{hit} disaster soums: the rule paid" aria-label="{r["winter"]}: {hit} disaster soums caught"/>')
        P.append(f'<rect x="{x:.1f}" y="{ym:.1f}" width="{bw:.1f}" height="{miss*scale:.1f}" class="miss" data-tip-mn="{int(r["year"])-1}-{r["year"]} оны өвөл|Хорогдол их, дүрэм төлбөр олгоогүй: {miss} сум" data-tip="Winter {r["winter"]}|{miss} disaster soums: the rule missed them" aria-label="{r["winter"]}: {miss} disaster soums missed"/>')
        P.append(f'<rect x="{x:.1f}" y="{mid:.1f}" width="{bw:.1f}" height="{fal*scale:.1f}" class="fal" data-tip-mn="{int(r["year"])-1}-{r["year"]} оны өвөл|Хорогдол бага байхад төлбөр олгосон: {fal} сум" data-tip="Winter {r["winter"]}|{fal} soums paid with no disaster" aria-label="{r["winter"]}: {fal} soums paid without a disaster"/>')
        P.append(f'<text x="{x+bw/2:.1f}" y="{H-6}" class="ax" text-anchor="middle">{r["winter"]}</text>')
    P.append(f'<line x1="{L}" x2="{W-R}" y1="{mid}" y2="{mid}" class="base"/>')
    P.append(f'<text x="{L+6}" y="{T+4}" class="lab" data-mn="Мал 6 ба түүнээс дээш хувиар хорогдсон сум">Soums where 6% or more died</text>')
    P.append(f'<text x="{W-R-6}" y="{mid+200*scale-8:.1f}" class="lab" text-anchor="end" data-mn="Хорогдол бага байхад төлбөр олгосон сум">Soums paid with no disaster</text>')
    P.append("</svg>")
    tot = lambda k: sum(int(r[k]) for r in rows)
    return "".join(P), tot("hits"), tot("missed"), tot("false")


# ---------------------------------------------------------------------------------------------
# Insurance as it has actually worked (data from 20_insurance_uptake.py, see D36)
# A policy bought in year Y covers winter Y/Y+1 (panel year Y+1).
# Figures that exist only in published reports (not in a data table) are kept here, each with its source:
PAYOUT_2024 = {   # households paid for the 2023/24 dzud, by payout size (Mongolian Re via mass.mn/n/96793 and
                  # itoim.mn/a/2024/10/10/economy/rot, both accessed 2026-12-09). Total paid: 16.8 billion MNT.
    "up to ₮500,000": 13017, "₮0.5–1 million": 3983, "₮1–5 million": 4805,
    "₮5 million +": 203 + 15 + 10}
PAYOUT_2024_MN = ["500,000 төгрөг хүртэл", "0.5–1 сая төгрөг", "1–5 сая төгрөг", "5 сая төгрөгөөс дээш"]
PAID_2024_BN = 16.8
SITE_VERSION = "1.0"   # D70: raise when the data or the method changes
DATA_UPDATED = "2026-12-21"   # D70: date of the latest download from the sources (not the build date)
SITE_URL = "https://zud.pages.dev/"   # D81: the public address once deployed, ending in "/", e.g. "https://example.github.io/dzud/"; makes link previews work
PAID_CUM_BN, PAID_CUM_HH = 26.1, 65000   # paid since the 2014 law, as of Jan 2025 (ikon.mn/n/3bsi, 2025-01-17)


def insurance_data():
    nat, soum = [], {}
    with open(ROOT / "data/processed/insurance_uptake_2010_2025.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            y = int(r["policy_year"])
            ih = int(float(r["insured_households"])) if r["insured_households"] else None
            hh = int(float(r["herder_households"])) if r["herder_households"] else None
            if r["level"] == "national":
                nat.append({"year": y, "winter": r["covers_winter"], "ins": ih, "hh": hh,
                            "up": float(r["uptake_pct"]), "prem_m": float(r["premium_million_mnt"]),
                            "pph": int(float(r["premium_per_household_mnt"]))})
            elif r["level"] == "soum":
                soum[(r["code"], y)] = (float(r["uptake_pct"]) if r["uptake_pct"] else None, ih, hh)
    nat.sort(key=lambda r: r["year"])
    with open(ROOT / "outputs/insurance_reality_check.csv", encoding="utf-8") as fh:
        rc = {int(r["panel_year"]): r for r in csv.DictReader(fh)}
    return nat, soum, rc


def uptake_svg(nat):
    """Bars: herder households insured, by the winter the policy covered."""
    W, H, L, R, T, B = 1200, 330, 56, 8, 40, 34
    top = 40000
    n = len(nat); step = (W - L - R) / n; bw = step * 0.62
    sy = lambda v: T + (H - T - B) * (1 - v / top)
    peak = max(nat, key=lambda r: r["ins"])
    P = [f'<svg viewBox="0 0 {W} {H}" class="hist upt" role="img" aria-labelledby="up-t up-d">'
         f'<title id="up-t" data-mn="Малын индексжүүлсэн даатгалтай малчин өрх, {wmn_(nat[0]["winter"])} – {wmn_(nat[-1]["winter"])} оны өвөл">Herder households with index-based livestock insurance, winters {nat[0]["winter"]} to {nat[-1]["winter"]}</title>'
         f'<desc id="up-d" data-mn="Нэг багана = нэг өвөл. Хамгийн олон өрх {wmn_(peak["winter"])} оны зудын өвөл даатгуулсан бөгөөд дараа жил нь эрс цөөрсөн.">One bar per winter. The most households were insured for the dzud winter {peak["winter"]}; '
         f'the number fell sharply the year after.</desc>']
    for g in (10000, 20000, 30000, 40000):
        y = sy(g)
        P.append(f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
                 f'<text x="{L-8}" y="{y+4:.1f}" class="ax" text-anchor="end">{g//1000}k</text>')
    P.append(f'<line x1="{L}" x2="{W-R}" y1="{sy(0):.1f}" y2="{sy(0):.1f}" class="base"/>')
    for i, r in enumerate(nat):
        x = L + i * step + (step - bw) / 2; y = sy(r["ins"])
        a, b = int(r["winter"][:4]), int(r["winter"][:4]) + 1
        cls = "u peak" if r is peak else "u"
        P.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{sy(0)-y:.1f}" class="{cls}" '
                 f'data-tip="Winter {r["winter"]}|{r["ins"]:,} households insured|{r["up"]:.1f}% of {r["hh"]:,} herder households|Premiums: ₮{r["prem_m"]:,.0f} million" '
                 f'data-tip-mn="{a}-{b} оны өвөл|{r["ins"]:,} өрх даатгуулсан|Нийт {r["hh"]:,} малчин өрхийн {r["up"]:.1f}%|Хураамж: {r["prem_m"]:,.0f} сая төгрөг" '
                 f'aria-label="Winter {r["winter"]}: {r["ins"]:,} households insured, {r["up"]:.1f}%"/>')
        if i % 3 == 0 or i == n - 1:
            P.append(f'<text x="{x+bw/2:.1f}" y="{H-12}" class="ax" text-anchor="middle">{r["winter"]}</text>')
    # notes on the dzud winter and the year after
    i = nat.index(peak); x = L + i * step + step / 2
    P.append(f'<text x="{x:.1f}" y="{sy(peak["ins"])-22:.1f}" class="lab" text-anchor="middle" data-mn="Зудын өвөл">The dzud winter</text>'
             f'<text x="{x:.1f}" y="{sy(peak["ins"])-7:.1f}" class="lab strong" text-anchor="middle">{peak["ins"]:,}</text>')
    if i + 1 < n:
        nx = nat[i + 1]; x2 = L + (i + 1) * step + step / 2
        P.append(f'<text x="{x2:.1f}" y="{sy(nx["ins"])-22:.1f}" class="lab" text-anchor="middle" data-mn="Дараа жил">A year later</text>'
                 f'<text x="{x2:.1f}" y="{sy(nx["ins"])-7:.1f}" class="lab strong" text-anchor="middle">{nx["ins"]:,}</text>')
    P.append("</svg>")
    return "".join(P)


def waffle(insured):
    """100 squares: what happened to the households insured for the 2023/24 winter."""
    paid = sum(PAYOUT_2024.values())
    groups = [("none", insured - paid, "got nothing (the soum stayed under the threshold)", "юу ч аваагүй (сум босго даваагүй)")]
    keys = list(PAYOUT_2024)
    for k, mn, cls in zip(keys, PAYOUT_2024_MN, ("p1", "p2", "p3", "p4")):
        groups.append((cls, PAYOUT_2024[k], k, mn))
    # largest-remainder rounding so the squares add up to exactly 100
    raw = [g[1] / insured * 100 for g in groups]
    base = [int(v) for v in raw]
    for j in sorted(range(len(raw)), key=lambda j: -(raw[j] - base[j]))[:100 - sum(base)]:
        base[j] += 1
    cells = "".join(f'<i class="{g[0]}"></i>' * n for g, n in zip(groups, base))
    key = "".join(f'<li><i class="{g[0]}"></i><span><b>{g[1]:,}</b> <span data-mn="{g[3]}">{g[2]}</span></span></li>' for g in groups)
    return cells, key, paid


def new_findings():
    """Numbers for the 5% threshold, uptake and NDVI paragraphs (scripts 21, 22, 24, 25; D42, D44, D46, D48, D49)."""
    rd = lambda rel: list(csv.DictReader(open(ROOT / rel, encoding="utf-8")))
    t = rd("outputs/threshold_5pct_vs_6pct.csv")
    tt = {r["measure"]: float(r["value"]) for r in rd("outputs/threshold_5pct_vs_6pct_totals.csv")}
    q = {r["su_per_household"]: r for r in rd("outputs/uptake_by_herd_quarter.csv")}   # first column = herd-size quarter
    u = {r["group"]: r for r in rd("outputs/uptake_after_bad_winters.csv")}
    n = {r[""]: float(r["value"]) for r in rd("outputs/ndvi_summary.csv")}
    rc = rd("outputs/rain_crosscheck_2023.csv")
    stn = [r for r in rd("outputs/station_rain_check_2023.csv") if r["station_2023_pct"]]          # scripts/30, D56
    stv = [float(r["station_2023_pct"]) for r in stn]
    pr = {}
    for r in rd("outputs/power_rule_comparison.csv"):                      # scripts/26, D51
        kind = "era5" if r["rule"].startswith("ERA5-Land") else "fair" if "re-set" in r["rule"] else None
        if kind:
            pr[(r["sample"], kind)] = float(r["caught_pct"])
    from statistics import median
    ot = {r["measure"]: r["value"] for r in rd("outputs/payout_official_thresholds_totals.csv")}
    from collections import Counter
    th26 = Counter(r["first_threshold_pct"] for r in rd("data/processed/insurance_thresholds_2015_2028.csv")
                   if r["insurance_year"] == "2026" and not r["aimag_code"].startswith("5"))
    pw = median(float(r["power_2023_pct_normal"]) for r in rc)
    _th = th26_map()
    return {
        # D61: official thresholds (scripts/34, 35) replace the flat 6%/5% replay
        "__T26_S__": f'{int(ot["soum_winters_paid_2026"]):,}', "__T26_S0__": f'{int(ot["soum_winters_paid_official"]):,}',
        "__T26_P0__": f'{float(ot["payout_bn_official_all"]):.1f}', "__T26_P1__": f'{float(ot["payout_bn_2026_all"]):.1f}',
        "__T26_UP__": f'{float(ot["payout_change_pct_all"]):.0f}', "__T26_UPNO24__": f'{float(ot["payout_change_pct_without_2023_24"]):.0f}',
        "__T26_LR0__": f'{float(ot["per_100_premium_official"]):.0f}', "__T26_LR1__": f'{float(ot["per_100_premium_2026"]):.0f}',
        "__T5_W0__": ot["first_winter"], "__T5_W0_MN__": f'{ot["first_winter"][:4]}-{int(ot["first_winter"][:4]) + 1}',
        "__TH26_4__": str(th26["4"]), "__TH26_5__": str(th26["5"]), "__TH26_6__": str(th26["6"]),
        "__T26_MORE__": f'{int(ot["soum_winters_paid_2026"]) - int(ot["soum_winters_paid_official"]):,}',
        "__TH26_SVG__": _th[0], "__TH_LOW__": str(_th[1]), "__TH_SAME__": str(_th[2]), "__TH_HIGH__": str(_th[3]),
        "__UPQ1__": f'{float(q["smallest"]["median_uptake_pct"]):.0f}', "__UPQ4__": f'{float(q["largest"]["median_uptake_pct"]):.0f}',
        "__UP30__": f'{-float(u["30%+"]["median_change_pct"]):.0f}', "__UPMOD__": f'{float(u["6-15%"]["median_change_pct"]):.0f}',
        "__UPHH30__": f'{float(u["30%+"]["median_herder_hh_change_pct"]):+.1f}'.replace("-", "−"),
        "__N0910__": f'{n["median_ndvi_pct_2009_10"]:.0f}', "__N2324__": f'{n["median_ndvi_pct_2023_24"]:.0f}',
        "__CH__": f'{n["caught_pct_chosen"]:.0f}', "__CHN__": f'{n["caught_pct_chosen_or_ndvi"]:.0f}',
        "__EXTRA__": f'{n["extra_payouts_ndvi_disaster_pct"]:.0f}', "__BASE__": f'{n["disaster_rate_pct"]:.0f}',
        "__R2324__": f'{n["median_rain_pct_2023_24"]:.0f}', "__PW2324__": f"{pw:.0f}", "__PWN__": str(len(rc)),
        "__SNOW24__": f'{n["caught_2023_24_by_snow"]:.0f}', "__DIS24__": f'{n["disasters_2023_24"]:.0f}',
        "__SENS__": f'{n["caught_pct_if_2023_rain_unknown"]:.0f}',
        "__ST_N__": str(len(stn)), "__ST_MED__": f"{median(stv):.0f}", "__ST_DRY__": str(sum(v < 70 for v in stv)),
        "__PWR_ALL__": f'{pr[("all winters", "fair")]:.0f}', "__PWR_NO24__": f'{pr[("without 2023/24", "fair")]:.0f}',
        "__ERA_NO24__": f'{pr[("without 2023/24", "era5")]:.0f}',
    }


def map_data():
    cw = {}
    with open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["map_pcode"]:
                cw[r["map_pcode"]] = r
    f = lambda x, t=float: t(x) if x not in ("", None) else None
    panel, n_rows, n_in, ndvi = {}, 0, 0, {}
    with open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            n_rows += 1
            n_in += r.get("in_analysis") in ("1", "True", "true")
            ndvi[(r["code"], r["year"])] = f(r.get("s_prev_summer_ndvi_pct_normal"))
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
    # [7] share of herder households insured for this winter, [8] insured households, [9] herder households
    _, ins_soum, _ = insurance_data()
    for code, yrs in panel.items():
        for y, row in yrs.items():
            u = ins_soum.get((code, int(y) - 1), (None, None, None))
            row.extend(u)
    # [10] pasture greenness the summer before, % of the soum's 2000-2024 normal (scripts/07c, D48)
    for code, yrs in panel.items():
        for y, row in yrs.items():
            row.append(ndvi.get((code, y)))
    aimag_mn = {}
    with open(ROOT / "data/processed/places.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["level"] == "aimag":
                aimag_mn[r["code"]] = r["aimag_name_mn"].strip() or r["name_mn"].strip()
    soums = []
    with open(ROOT / "data/raw/boundaries/mng_admin2.geojson", encoding="utf-8") as fh:
        for ft in json.load(fh)["features"]:
            c = cw.get(ft["properties"]["adm2_pcode"])
            soums.append({"d": draftmap.path(ft["geometry"], 0.6),
                          # D74: names and code for the soum page
                          **({"c": c["nso_code"], "ne": c["nso_name_en"], "nm": c["nso_name_mn"], "ae": c["aimag_name_en"],
                              "am": aimag_mn.get(c["nso_code"][:3], "")} if c else {}),
                          # Ulaanbaatar's units are districts (дүүрэг), not soums (D76)
                          "n": (f"{c['nso_name_en']} district ({c['nso_name_mn']}), Ulaanbaatar" if c["nso_code"].startswith("5")
                                else f"{c['nso_name_en']} ({c['nso_name_mn']}), {c['aimag_name_en']}") if c
                          else ft["properties"]["adm2_name"],
                          "m": (f"{c['nso_name_mn']} дүүрэг, Улаанбаатар хот" if c["nso_code"].startswith("5")
                                else f"{c['nso_name_mn']} сум, {aimag_mn.get(c['nso_code'][:3], '')} аймаг") if c
                          else ft["properties"].get("adm2_name1", ""),
                          "v": panel.get(c["nso_code"], {}) if c else {}})
    with open(ROOT / "data/raw/boundaries/mng_admin1.geojson", encoding="utf-8") as fh:
        aimags = [draftmap.path(ft["geometry"], 0.8) for ft in json.load(fh)["features"]]
    w, h = draftmap.xy(120.2, 41.4)
    years = sorted({int(y) for v in panel.values() for y in v})
    return soums, aimags, w, h, years, n_rows, n_in



def th26_map():
    """D73: static map of the 2026 first thresholds (Resolution No. 39 of 2026), and change vs 2025."""
    cw = {}
    with open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["map_pcode"]:
                cw[r["map_pcode"]] = r
    th = {}
    with open(ROOT / "data/processed/insurance_thresholds_2015_2028.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["aimag_code"].startswith("5"):
                continue
            th.setdefault(r["insurance_year"], {})[r["soum_code"]] = (float(r["first_threshold_pct"]), r)
    t26, t25 = th["2026"], th["2025"]
    low = sum(1 for c, (v, _) in t26.items() if c in t25 and v < t25[c][0])
    same = sum(1 for c, (v, _) in t26.items() if c in t25 and v == t25[c][0])
    high = sum(1 for c, (v, _) in t26.items() if c in t25 and v > t25[c][0])
    w, h = draftmap.xy(120.2, 41.4)
    rows = []   # one entry per boundary feature, same order as the interactive map's soum list
    with open(ROOT / "data/raw/boundaries/mng_admin2.geojson", encoding="utf-8") as fh:
        for ft in json.load(fh)["features"]:
            c = cw.get(ft["properties"]["adm2_pcode"])
            code = c["nso_code"] if c else None
            if code in t26:
                v, r = t26[code]
                old = t25.get(code, (None,))[0]
                rows.append([int(v), f'{r["soum_name_en"]}, {r["aimag_name_en"]}|First threshold 2026: {v:.0f}%' + (f' (2025: {old:.0f}%)' if old else ""),
                             f'{r["soum_name_mn"]} сум|2026 оны нэгдүгээр босго: {v:.0f}%' + (f' (2025 онд {old:.0f}%)' if old else "")])
            else:
                nm = f'{c["nso_name_en"]}, {c["aimag_name_en"]}' if c else ft["properties"]["adm2_name"]
                rows.append([0, f"{nm}|Not listed in Resolution No. 39", f'{c["nso_name_mn"] if c else nm}|39 дүгээр тогтоолд тусгаагүй'])
    svg = (f'<svg viewBox="0 0 {w:.0f} {h:.0f}" id="thsvg" role="img" aria-labelledby="th-t">'
           f'<title id="th-t" data-mn="Сум бүрийн нэгдүгээр босго, 2026–2028">First threshold by soum, 2026–2028</title></svg>'
           f'<script>window.TH26={json.dumps(rows, ensure_ascii=False, separators=(",", ":"))};</script>')
    return svg, low, same, high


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
    ubx, uby = draftmap.xy(106.92, 47.92)   # Ulaanbaatar, for orientation on the map
    # files the page needs next to it: 3D library, the ger scene, downloadable tables
    (SITE / "data").mkdir(exist_ok=True)
    # D69: the 3D ger opening is no longer used; three.js and ger.js are not copied (kept in scripts/ for reference)
    (SITE / "vendor/lenis").mkdir(parents=True, exist_ok=True)          # smooth scrolling (MIT), D53
    for f in ("lenis.min.js", "LICENSE"):
        shutil.copy(ROOT / "scripts/vendor/lenis" / f, SITE / "vendor/lenis" / f)
    shutil.copy(ROOT / "scripts/vendor/share.png", SITE / "share.png")   # D81: link preview image
    shutil.copy(ROOT / "scripts/vendor/apple-touch-icon.png", SITE / "apple-touch-icon.png")   # D85: home-screen icon
    (SITE / "fonts").mkdir(exist_ok=True)
    for f in (ROOT / "scripts/vendor/fonts").glob("*"):
        if f.suffix in (".woff2", ".txt"):
            shutil.copy(f, SITE / "fonts" / f.name)
    for f in ("data/processed/soum_panel_with_weather_2012_2025.csv",
              "data/processed/aimag_panel_with_weather_1971_2025.csv", "docs/codebook.csv",
              "data/processed/insurance_uptake_2010_2025.csv", "docs/codebook_extra.csv"):
        shutil.copy(ROOT / f, SITE / "data" / pathlib.Path(f).name)
    sys.path.insert(0, str(ROOT / "scripts"))
    import site_catalogue                                   # D59: list of the 30 extra tables
    cat_html, cat_n, cat_rows = site_catalogue.build(ROOT, SITE)
    sheep_n = 24

    def fmt_m(thousand):
        return f"{thousand/1000:.1f} million"

    def fmt_m_mn(thousand):
        return f"{thousand/1000:.1f} сая"

    def wmn(winter):          # "2009/10" -> "2009-2010"
        a = int(winter[:4])
        return f"{a}-{a+1}"

    y23, y24 = by_year.get(2023), by_year.get(2024)
    trig, t_hit, t_miss, t_false = trigger_svg()
    with open(ROOT / "outputs/chosen_trigger_summary.csv", encoding="utf-8") as fh:
        ts = {(r["sample"], r["loss_threshold_pct"]): r for r in csv.DictReader(fh)}
    test = ts[("test 2018/19-2024/25", "6")]
    with open(ROOT / "outputs/chosen_trigger_aimag_history.csv", encoding="utf-8") as fh:
        ah = next(csv.DictReader(fh))
    with open(ROOT / "outputs/early_trigger_fixed_rules.csv", encoding="utf-8") as fh:
        er = {(r["rule"][:1], r["period"]): r for r in csv.DictReader(fh)}
    labels = {"A": ("1 October", "Summer rain under 70% of usual", "10 дугаар сарын 1", "Зуны хур тунадас олон жилийн дунджийн 70%-иас бага"),
              "B": ("1 January", "Dry summer, or October–December snow 4 cm deeper than usual", "1 дүгээр сарын 1", "Зун гантай, эсвэл 10–12 дугаар сарын цас дунджаас 4 см-ээр зузаан"),
              "C": ("1 April", "Dry summer, or November–March snow 4 cm deeper than usual", "4 дүгээр сарын 1", "Зун гантай, эсвэл 11–3 дугаар сарын цас дунджаас 4 см-ээр зузаан")}
    top = sorted(hist, key=lambda r: -r["pct"])[:3]
    ev = lambda k, period: f'{float(er[(k, period)]["caught_pct"]):.0f}'
    early_rows = "".join(
        f'<tr><td class="n" data-mn="{labels[k][2]}">{labels[k][0]}</td><td data-mn="{labels[k][3]}">{labels[k][1]}</td>'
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
        "__MW__": f"{w:.0f}", "__MH__": f"{h:.0f}", "__UBX__": f"{ubx:.1f}", "__UBY__": f"{uby:.1f}",
        "__NAT__": json.dumps({str(r["year"]): r["pct"] for r in hist}),
        "__TOP2_PCT__": f'{top[1]["pct"]}', "__TOP2_W__": top[1]["winter"], "__TOP2_W_MN__": wmn(top[1]["winter"]),
        "__TOP3_PCT__": f'{top[2]["pct"]}', "__TOP3_W__": top[2]["winter"], "__TOP3_W_MN__": wmn(top[2]["winter"]),
        "__WORST_PCT1__": f'{worst["pct"]}',
        "__E_A__": ev("A", "soum 2011/12-2024/25"), "__E_B__": ev("B", "soum 2011/12-2024/25"), "__E_C__": ev("C", "soum 2011/12-2024/25"),
        "__E_A2__": ev("A", "soum without 2023/24"), "__E_B2__": ev("B", "soum without 2023/24"), "__E_C2__": ev("C", "soum without 2023/24"),
        "__SHEEP__": str(sheep_n), "__LOST__": str(round(sheep_n * worst["pct"] / 100)),
        "__LOST_SHARE__": f'{worst["pct"] / 100:.4f}',
        "__WORST_WINTER_MN__": wmn(worst["winter"]), "__WORST_DEATHS_MN__": fmt_m_mn(worst["losses"]),
        "__FIRST_WINTER_MN__": wmn(hist[0]["winter"]), "__LAST_WINTER_MN__": wmn(hist[-1]["winter"]),
        "__D23_MN__": fmt_m_mn(y23["losses"]), "__D24_MN__": fmt_m_mn(y24["losses"]), "__H22_MN__": fmt_m_mn(y23["start"]),
        "__W0_MN__": f"{years[0]-1}-{years[0]}", "__W1_MN__": f"{years[-1]-1}-{years[-1]}",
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
    # insurance as it has worked
    nat_ins, _, rc = insurance_data()
    by_w = {r["winter"]: r for r in nat_ins}
    dz = by_w["2023/24"]; after = by_w["2024/25"]
    ups = [r["up"] for r in nat_ins]
    r24 = rc[2024]
    ot = {r["measure"]: r["value"] for r in csv.DictReader(open(ROOT / "outputs/payout_official_thresholds_totals.csv", encoding="utf-8"))}   # D61
    est_cum = float(ot["est_cum_bn_official_2015_2024"])                     # winters 2014/15-2023/24, official thresholds
    cells, wkey, paid_hh = waffle(dz["ins"])
    prem_rate = 4965484303 / 149082650669.64 * 100   # national premiums / insured value, 2023 (lawforum 4624, Table 1)
    with open(ROOT / "outputs/chosen_trigger_by_winter.csv", encoding="utf-8") as fh:
        bw = [r for r in csv.DictReader(fh) if r["winter"] != "2023/24"]
    h_ = sum(int(r["hits"]) for r in bw); m_ = sum(int(r["missed"]) for r in bw)
    sub.update({
        "__NO2324_RATE__": f"{100 * h_ / (h_ + m_):.0f}", "__NO2324_N__": str(len(bw)),
        "__EST24_6__": f'{float(r24["est_payout_bn_mnt_by_species"]):.1f}',
        "__UPTAKE_SVG__": uptake_svg(nat_ins),
        "__UPT_MIN__": f"{min(ups):.0f}", "__UPT_MAX__": f"{max(ups):.0f}",
        "__INS_W0__": nat_ins[0]["winter"], "__INS_W1__": nat_ins[-1]["winter"],
        "__INS_W0_MN__": wmn(nat_ins[0]["winter"]), "__INS_W1_MN__": wmn(nat_ins[-1]["winter"]),
        "__DZ_INS__": f'{dz["ins"]:,}', "__DZ_UP__": f'{dz["up"]:.0f}', "__AFTER_INS__": f'{after["ins"]:,}',
        "__DROP__": f'{100 * (dz["ins"] - after["ins"]) / dz["ins"]:.0f}',
        "__HIT_N__": r24["soums_30pct_deaths"], "__HIT_PCT__": f'{float(r24["pct_insured_in_those_soums"]):.0f}',
        "__HIT_NONE__": f'{100 - float(r24["pct_insured_in_those_soums"]):.0f}',
        "__HIT_INS__": f'{int(r24["insured_hh_in_those_soums"]):,}', "__HIT_HH__": f'{int(r24["herder_hh_in_those_soums"]):,}',
        "__EST24__": f'{float(ot["est_2024_bn_official"]):.1f}', "__PAID24__": f"{PAID_2024_BN:.1f}",
        "__EST_CUM__": f"{est_cum:.1f}", "__PAID_CUM__": f"{PAID_CUM_BN:.1f}",
        "__EST24_W__": f'{float(ot["est_2024_bn_official"]) / PAID_2024_BN * 100:.1f}',
        "__EST_CUM_W__": f"{min(100, est_cum / max(est_cum, PAID_CUM_BN) * 100):.1f}",
        "__PAID_CUM_W__": f"{PAID_CUM_BN / max(est_cum, PAID_CUM_BN) * 100:.1f}",
        "__WAFFLE__": cells, "__WAFFLE_KEY__": wkey,
        "__PAID_HH__": f"{paid_hh:,}", "__PAID_SHARE__": f'{100 * paid_hh / dz["ins"]:.0f}',
        "__SMALL_SHARE__": f'{100 * PAYOUT_2024["up to ₮500,000"] / paid_hh:.0f}',
        "__AVG_PAY__": f"{round(PAID_2024_BN * 1e9 / paid_hh, -3):,.0f}", "__AVG_PREM__": f'{round(dz["pph"], -3):,}',
        "__N_INS_ROWS__": f'{count_rows("data/processed/insurance_uptake_2010_2025.csv"):,}',
        "__PREM_RATE__": f"{prem_rate:.1f}", "__PREM_RATE_JS__": f"{prem_rate / 100:.5f}",
    })
    sub.update(new_findings())
    sub.update({"__CAT_N__": str(cat_n), "__CAT_ROWS__": f"{cat_rows:,}"})
    import datetime                                          # D70: version and data date shown on the page
    today = datetime.date.fromisoformat(DATA_UPDATED)
    MN_MONTH = ["1 дүгээр", "2 дугаар", "3 дугаар", "4 дүгээр", "5 дугаар", "6 дугаар", "7 дугаар", "8 дугаар", "9 дүгээр", "10 дугаар", "11 дүгээр", "12 дугаар"]
    sub["__VERSION__"] = SITE_VERSION
    sub["__UPDATED__"] = f"{today.day} {today.strftime('%B')} {today.year}"
    sub["__UPDATED_MN__"] = f"{today.year} оны {MN_MONTH[today.month - 1]} сарын {today.day}"
    MLA_MONTH = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]   # D87: MLA 9 date style
    sub["__UPDATED_MLA__"] = f"{today.day} {MLA_MONTH[today.month - 1]} {today.year}"
    sub["__FONT_FACES__"] = (ROOT / "scripts/vendor/fonts/fonts.css").read_text(encoding="utf-8")
    page = TEMPLATE
    for k, v in sub.items():
        page = page.replace(k, v)
    _left = page.replace("__proto__", "").replace("__CATALOGUE__", "")   # NSO links contain "__", so the list goes in after this check
    assert "__" not in _left, "unfilled placeholder left in page: " + _left[max(0, _left.find("__") - 80):_left.find("__") + 40]
    page = page.replace("__CATALOGUE__", cat_html)
    import site_herd                                        # D69: the still 'herd' opening replaces the 3D ger opening
    page, hn = site_herd.apply(page, hist, {"version": sub["__VERSION__"], "updated": sub["__UPDATED__"], "updated_mn": sub["__UPDATED_MN__"]})
    import site_pages                                       # D74: separate pages and the soum page
    page = site_pages.apply(page, ROOT, sub["__MW__"], sub["__MH__"])
    import site_visuals                                     # D78: illustrations, "In short", rounded panels
    page = site_visuals.apply(page)
    if SITE_URL:                                            # D81: absolute addresses for link previews
        page = page.replace('<meta property="og:image" content="share.png">',
                            f'<meta property="og:image" content="{SITE_URL}share.png">\n<meta name="twitter:image" content="{SITE_URL}share.png">\n<meta property="og:url" content="{SITE_URL}">'
                            f'\n<link rel="canonical" href="{SITE_URL}">', 1)
    out = SITE / "index.html"
    out.write_text(page, encoding="utf-8")
    print(f"saved {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB) | herd today {hn['now_m']} m, died in three dzuds {hn['total_m']} m")
    print(f"worst winter {worst['winter']}: {worst['pct']}%  |  2022/23: {y23['pct']}%  |  2023/24: {y24['pct']}%")
    print(f"map: {len(soums)} soum shapes, winters {sub['__W0__']} to {sub['__W1__']}")


TEMPLATE = (ROOT / "scripts/site_template.html").read_text(encoding="utf-8")

if __name__ == "__main__":
    main()
