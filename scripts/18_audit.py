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
  - NDVI (pasture greenness): every analysis soum-winter has it, values plausible, known drought summers are brown
  - 5% threshold replay at 6% matches the insurance reality check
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

    # insurance uptake (20_insurance_uptake.py, D36)
    ipath = P / "insurance_uptake_2010_2025.csv"
    if ipath.exists():
        ins = read("insurance_uptake_2010_2025.csv")
        nat = {int(r["policy_year"]): r for r in ins if r["level"] == "national"}
        pub = {2015: 10317, 2020: 28526, 2023: 35703}
        gaps = {y: abs(float(nat[y]["insured_households"]) - v) / v * 100 for y, v in pub.items()}
        check("insurance: national insured households match published figures", max(gaps.values()) < 0.5,
              ", ".join(f"{y}: {g:.2f}%" for y, g in gaps.items()))
        ups = [float(r["uptake_pct"]) for r in nat.values()]
        check("insurance: national uptake between 0 and 30%", all(0 < u < 30 for u in ups), f"{min(ups):.1f}% to {max(ups):.1f}%")
        hhs = [float(r["herder_households"]) for r in nat.values()]
        check("insurance: herder households in households, not thousands", all(100000 < h < 300000 for h in hhs),
              f"{min(hhs):,.0f} to {max(hhs):,.0f}")
        over = [r for r in ins if r["level"] == "soum" and r["uptake_pct"] and float(r["uptake_pct"]) > 100]
        check("KNOWN: soum-years with more insured than herder households (L21)", not over,
              f"{len(over)} soum-years (non-herder livestock owners can insure)", warn_only=True)
        agg = defaultdict(float)
        for r in ins:
            if r["level"] == "aimag" and r["insured_households"]:
                agg[r["policy_year"]] += float(r["insured_households"])
        gap = max(abs(agg[str(y)] - float(r["insured_households"])) for y, r in nat.items())
        check("KNOWN NSO ISSUE: aimags add up to national insured households (L21)", gap < 0.5,
              f"largest gap {gap:.0f} households", warn_only=True)
    else:
        check("insurance uptake file exists", False, "run 20_insurance_uptake.py", warn_only=True)
    rpath = ROOT / "outputs" / "insurance_reality_check.csv"
    if rpath.exists():
        with open(rpath, encoding="utf-8") as fh:
            r24 = next(r for r in csv.DictReader(fh) if r["panel_year"] == "2024")
        est, paid = float(r24["est_payout_bn_mnt_total_rate"]), float(r24["actual_payout_bn_mnt"])
        check("insurance: law's formula on our data reproduces the 2024 payout within 15%", abs(est - paid) / paid < 0.15,
              f"estimate {est:.1f} bn vs paid {paid:.1f} bn MNT")

    # NDVI (D45, D46, D48)
    soum = read("soum_panel_with_weather_2012_2025.csv")
    if soum and "s_prev_summer_ndvi_pct_normal" in soum[0]:
        ina = [r for r in soum if r["in_analysis"] == "1" and r["is_ulaanbaatar"] == "0"]
        missing = {r["code"] for r in ina if f(r["s_prev_summer_ndvi_pct_normal"]) is None}
        check("NDVI: every analysis soum-winter has greenness, except lake-box soums (D48)", missing <= {"18510", "26746"},
              f"soums without NDVI: {sorted(missing) or 'none'}")
        nd = [f(r["s_prev_summer_ndvi"]) for r in soum if f(r["s_prev_summer_ndvi"]) is not None]
        check("NDVI: values between -0.2 and 1", all(-0.2 <= v <= 1 for v in nd), f"{min(nd):.3f} to {max(nd):.3f}")
        pc = [f(r["s_prev_summer_ndvi_pct_normal"]) for r in soum if f(r["s_prev_summer_ndvi_pct_normal"]) is not None]
        odd = [v for v in pc if not 20 <= v <= 250]
        check("NDVI: % of normal between 20 and 250", not odd, f"{len(odd)} of {len(pc)} outside")
        raw = read("ndvi_soum_summer_2000_2025.csv")
        by = defaultdict(list)
        for r in raw:
            by[r["summer_year"]].append(float(r["ndvi_summer_mean"]))
        nat = {y: sum(v) / len(v) for y, v in by.items()}
        brown = sorted(nat, key=nat.get)[:3]
        check("NDVI: brownest national summers include known droughts (2002, 2007)",
              {"2002", "2007"} <= set(brown), f"brownest: {', '.join(sorted(brown))}")
    else:
        check("NDVI in soum panel", False, "run 23_download_ndvi.py and 07c_merge_ndvi.py", warn_only=True)
    tpath = ROOT / "outputs" / "threshold_5pct_vs_6pct.csv"
    if tpath.exists() and rpath.exists():
        with open(tpath, encoding="utf-8") as fh:
            t = {r["panel_year"]: float(r["payout_bn_mnt_6pct"]) for r in csv.DictReader(fh)}
        with open(rpath, encoding="utf-8") as fh:
            q = {r["panel_year"]: float(r["est_payout_bn_mnt_by_species"]) for r in csv.DictReader(fh)}
        gap = max(abs(t[y] - q[y]) for y in t)
        check("5% replay: its 6% payouts equal the insurance reality check (by species)", gap < 0.011, f"largest gap {gap:.2f} bn MNT")

    # ---- added 2026-12-15: rain flag (D56) and the 30 extra NSO tables (D57) ----
    flagged = {r["year"] for r in soum if r.get("s_prev_summer_rain_flag")}
    check("summer-2023 rain flag only on 2024 rows (D56)", flagged == {"2024"}, f"flagged years: {sorted(flagged)}")
    ex = ROOT / "data/processed/extra"
    with open(ex / "_manifest.csv", encoding="utf-8") as fh:
        man = list(csv.DictReader(fh))
    missing = [m["name"] for m in man if not (ex / f"{m['name']}.csv").exists()]
    check("extra tables: every table in the list has its file", not missing and len(man) == 30, f"{len(man)} listed; missing: {missing}")
    bad_rows = []
    for m in man:
        with open(ex / f"{m['name']}.csv", encoding="utf-8") as fh:
            n = sum(1 for _ in fh) - 1
        if n != int(m["rows"]):
            bad_rows.append(m["name"])
    check("extra tables: row counts match the list", not bad_rows, f"mismatched: {bad_rows}")
    with open(ROOT / "outputs/extra_verification.csv", encoding="utf-8") as fh:
        st = [r["status"] for r in csv.DictReader(fh)]
    check("extra tables: none fail their checks (32_verify_extra)", all(s in ("verified", "consistent") for s in st),
          f"{st.count('verified')} cross-checked, {st.count('consistent')} checked, {len(st) - st.count('verified') - st.count('consistent')} other")
    site_ex = ROOT / "site/data/extra"
    stale = [m["name"] for m in man if not (site_ex / f"{m['name']}.csv").exists()
             or (site_ex / f"{m['name']}.csv").stat().st_size != (ex / f"{m['name']}.csv").stat().st_size]
    check("website downloads equal the database files", not stale, f"different or missing: {stale}")

    # ---- added 2026-12-15: official insurance thresholds (D61) ----
    with open(ROOT / "data/processed/insurance_thresholds_2015_2028.csv", encoding="utf-8") as fh:
        thr = list(csv.DictReader(fh))
    villages = {"18340", "26770"}    # Tsagaannuur and Khatgal: villages NSO lists with zero animals (places.csv); not in the 2026 table
    rural = {r["code"] for r in soum if r["is_ulaanbaatar"] == "0"} - villages
    gaps = [(y, c) for y in range(2015, 2029) for c in rural
            if not any(t["insurance_year"] == str(y) and t["soum_code"] == c for t in thr)] if len(rural) < 400 else []
    check("thresholds: every panel soum has official thresholds 2015-2028", not gaps, f"{len(gaps)} soum-years missing {gaps[:5]}")
    bad = [t for t in thr if not (4 <= float(t["first_threshold_pct"]) <= 6 and 25 <= float(t["second_threshold_pct"]) <= 35)]
    check("thresholds within the law's limits (first 5% +/-1, second 30% +/-5; law art. 7.2, 7.4)", not bad, f"{len(bad)} outside")
    with open(ROOT / "outputs/payout_official_thresholds.csv", encoding="utf-8") as fh:
        po = {r["panel_year"]: r for r in csv.DictReader(fh)}
    g = float(po["2024"]["official_vs_actual_pct"])
    check("insurance: official thresholds reproduce the 2024 payout within 15%", abs(g) < 15,
          f"estimate {po['2024']['est_payout_bn_mnt_official']} bn vs paid {po['2024']['actual_payout_bn_mnt']} bn ({g:+.1f}%)")

    print(f"\n{results.count('PASS')} pass, {results.count('WARN')} warn, {results.count('FAIL')} fail")
    sys.exit(1 if "FAIL" in results else 0)


if __name__ == "__main__":
    main()
