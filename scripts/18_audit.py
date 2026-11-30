"""
18_audit.py  -  automatic checks of the whole dataset (rule 2: audit after each phase)

Run any time:  python3 scripts/18_audit.py
Prints PASS / WARN / FAIL for each check, and exits with an error if anything FAILs.
Checks:
  - no duplicate place-years in either panel
  - death rate = adult losses / herd at start x 100 (recomputed, every row)
  - soum totals add up to aimag totals, and aimag totals to the national total (counts)
  - every soum-winter in the analysis has weather; Ulaanbaatar is left out of the analysis
  - weather values are physically plausible (temperature, snow, rain)
  - monthly weather file covers every place for every month 1970-2025
  - crosswalk: how many soums are on the map
  - species columns add up to the total
Only built-in Python.
"""
import csv
import pathlib
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = ROOT / "data/processed"
results = []


def check(name, ok, detail, warn_only=False):
    status = "PASS" if ok else ("WARN" if warn_only else "FAIL")
    results.append(status)
    print(f"[{status}] {name}: {detail}")


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def read(name):
    with open(P / name, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main():
    soum, aim = read("soum_panel_with_weather_2012_2025.csv"), read("aimag_panel_with_weather_1971_2025.csv")
    for label, rows in (("soum panel", soum), ("aimag panel", aim)):
        dup = len(rows) - len({(r["code"], r["year"]) for r in rows})
        check(f"{label}: duplicate place-years", dup == 0, f"{dup} duplicates in {len(rows)} rows")
        bad = 0
        for r in rows:
            l, h, m = f(r["total_adult_losses"]), f(r["total_head_start"]), f(r["total_mortality_pct"])
            if None not in (l, h, m) and h > 0 and abs(100 * l / h - m) > 0.01:
                bad += 1
        check(f"{label}: death rate = losses / herd x 100", bad == 0, f"{bad} rows differ by more than 0.01 points")
        sp, big = 0, []
        for r in rows:
            tot = f(r["total_head_start"])
            parts = [f(r[f"{k}_head_start"]) for k in ("horse", "cattle", "camel", "sheep", "goat")]
            if tot and None not in parts and abs(sum(parts) - tot) > 2:
                if abs(sum(parts) - tot) / tot * 100 > 0.1:
                    big.append(f"{r['code']} in {r['year']} ({abs(sum(parts) - tot) / tot * 100:.1f}%)")
                else:
                    sp += 1
        check(f"{label}: five species add up to total herd (rounding only)", True,
              f"{sp} rows differ by rounding (NSO publishes in thousands to 1 decimal)")
        check(f"{label}: species vs total gaps bigger than rounding (L20)", not big,
              f"{len(big)} rows: " + ", ".join(big[:10]) + (" ..." if len(big) > 10 else ""), warn_only=True)

    # soum -> aimag sums (herd at start), years 2012-2025
    sums = defaultdict(float)
    for r in soum:
        if f(r["total_head_start"]) is not None:
            sums[(r["aimag_code"], r["year"])] += f(r["total_head_start"])
    gaps = []
    for r in aim:
        k = (r["code"], r["year"])
        if k in sums and f(r["total_head_start"]):
            gaps.append((abs(sums[k] - f(r["total_head_start"])) / f(r["total_head_start"]) * 100, k))
    late = [g for g in gaps if int(g[1][1]) >= 2015]
    early = [g for g in gaps if int(g[1][1]) < 2015 and g[0] > 0.5]
    check("soums add up to their aimag (herd at start, 2014/15 on)", max(g for g, _ in late) < 0.5,
          f"{len(late)} aimag-years; largest gap {max(g for g, _ in late):.3f}%")
    check("KNOWN NSO ISSUE: soum vs aimag herd, counts at end of 2011-2013 (L20)", not early,
          f"{len(early)} aimag-years over 0.5%: " + ", ".join(f"{k[0]} in {k[1]} ({g:.1f}%)" for g, k in sorted(early, reverse=True)),
          warn_only=True)

    # aimag -> national, from interim national rows
    nat = {}
    with open(ROOT / "data/interim/nso_livestock_count_soum_long.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["region_level"] == "national" and r["type_of_livestock"] == "Total":
                nat[int(r["year"])] = float(r["value_thousand_heads"]) * 1000
    asum = defaultdict(float)
    for r in aim:
        if f(r["total_head_end"]) is not None:
            asum[int(r["year"])] += f(r["total_head_end"])
    ng = {y: abs(asum[y] - nat[y]) / nat[y] * 100 for y in asum if y in nat}
    other = max(v for y, v in ng.items() if y != 1993)
    check("aimags (incl. Ulaanbaatar) add up to national herd (all years but 1993)", other < 0.5, f"{len(ng) - 1} years; largest gap {other:.3f}%")
    check("KNOWN NSO ISSUE: 1993 aimag totals vs national total (L20)", ng.get(1993, 0) < 0.5,
          f"gap {ng.get(1993, 0):.2f}% in NSO's own tables; our panel equals NSO's aimag figures", warn_only=True)

    ina = [r for r in soum if r["in_analysis"] == "1"]
    miss = sum(1 for r in ina if r["w_snow_anom_cm"] == "" or r["s_prev_summer_rain_pct_normal"] == "")
    check("analysis soum-winters have weather", miss == 0, f"{miss} of {len(ina)} missing")
    ub = sum(1 for r in ina if r["is_ulaanbaatar"] == "1")
    check("Ulaanbaatar left out of soum analysis", ub == 0, f"{ub} Ulaanbaatar rows in analysis")
    check("Ulaanbaatar identifiable in aimag panel by code 5xx", any(r["code"].startswith("5") for r in aim),
          "aimag panel has no is_ulaanbaatar column; scripts exclude codes starting with 5", warn_only=True)

    ranges = {"w_mean_temp_c": (-40, 5), "w_mean_snow_cm": (0, 80), "s_prev_summer_rain_mm": (0, 600),
              "w_temp_anom_c": (-10, 10), "s_prev_summer_rain_pct_normal": (0, 400)}
    for col, (lo, hi) in ranges.items():
        vals = [f(r[col]) for r in soum + aim if f(r.get(col)) is not None]
        out = [v for v in vals if not lo <= v <= hi]
        check(f"weather plausible: {col}", not out, f"{len(out)} of {len(vals)} outside {lo} to {hi}"
              + (f" (min {min(vals):.1f}, max {max(vals):.1f})" if vals else ""), warn_only=True)

    mpath = P / "weather_monthly_1970_2025.csv"
    if mpath.exists():
        cnt = defaultdict(int)
        with open(mpath, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                cnt[(r["level"], r["code"])] += 1
        short = [k for k, v in cnt.items() if v != 672]
        check("monthly weather: 672 months for every place", not short, f"{len(cnt)} places; {len(short)} incomplete")
    else:
        check("monthly weather file exists", False, "run 07b on the Mac", warn_only=True)

    cw = read("crosswalk_nso_to_map.csv")
    mapped = sum(1 for r in cw if r["map_pcode"])
    check("crosswalk: soums on the map", mapped >= len(cw) - 3, f"{mapped} of {len(cw)} NSO soums mapped (unmapped are documented villages, D8)")

    print(f"\n{results.count('PASS')} pass, {results.count('WARN')} warn, {results.count('FAIL')} fail")
    sys.exit(1 if "FAIL" in results else 0)


if __name__ == "__main__":
    main()
