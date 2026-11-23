"""
09_first_look.py  -  Phase 2 audit and first look (Rule 2)

Part 1 - Audit of the final panels: row counts, missing values, value ranges,
         and whether every analysis row has weather.
Part 2 - First look: how strongly is each winter weather measure ASSOCIATED
         with livestock death rates? (Spearman rank correlation: +1 = always
         rise together, 0 = no pattern, -1 = always move opposite.)
         Association, not causation: herd size, pasture, prices, aid and
         policy also matter (see LIMITATIONS.md).
Writes outputs/first_look_summary.csv.
Only built-in Python; no internet.
"""
import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEATHER = ["w_temp_anom_c", "w_coldest_month_temp_c", "w_snow_anom_cm", "w_max_month_snow_cm",
           "w_snowfall_pct_normal", "s_prev_summer_rain_pct_normal",
           "sp_temp_anom_c", "sp_snow_anom_cm", "sp_snowfall_pct_normal",
           "a_soil_moist_pct_normal", "w_snow_density_anom"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sx = sum((a - mx) ** 2 for a in rx) ** 0.5
    sy = sum((b - my) ** 2 for b in ry) ** 0.5
    return cov / (sx * sy) if sx and sy else None


def audit(rows, label, key_cols):
    print(f"\nAUDIT {label}: {len(rows)} rows, {len(rows[0])} columns")
    for c in key_cols:
        vals = [num(r[c]) for r in rows]
        ok = [v for v in vals if v is not None]
        print(f"  {c:32} missing {len(vals) - len(ok):5}   min {min(ok):9.1f}   max {max(ok):9.1f}")


def main():
    soum = list(csv.DictReader(open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8")))
    aim = list(csv.DictReader(open(ROOT / "data/processed/aimag_panel_with_weather_1971_2025.csv", encoding="utf-8")))
    audit(soum, "soum panel 2012-2025", ["total_head_start", "total_adult_losses", "total_mortality_pct"] + WEATHER)
    audit(aim, "aimag panel 1971-2025", ["total_head_start", "total_adult_losses", "total_mortality_pct"] + WEATHER)
    inan = [r for r in soum if r["in_analysis"] == "1"]
    print(f"\n  soum analysis rows: {len(inan)}; without weather: {sum(1 for r in inan if r['w_mean_snow_cm'] == '')}")
    dup = len(soum) - len({(r['code'], r['year']) for r in soum})
    print(f"  duplicate soum-years: {dup}")

    out = []
    print("\nFIRST LOOK: association with total death rate (Spearman)")
    for label, rows in (("soum 2012-2025 (in analysis)", inan),
                        ("soum 2014-2025 (no rounded years, no low-death flags)",
                         [r for r in inan if r["flag_rounded_2012_2013"] == "0" and r["flag_very_low_deaths"] == "0"]),
                        ("aimag 1971-2025 (excl. Ulaanbaatar)", [r for r in aim if r["code"] != "511"])):
        print(f"  {label}:")
        for w in WEATHER:
            pairs = [(num(r[w]), num(r["total_mortality_pct"])) for r in rows]
            pairs = [p for p in pairs if None not in p]
            rho = spearman([p[0] for p in pairs], [p[1] for p in pairs])
            print(f"    {w:32} rho = {rho:+.2f}   (n = {len(pairs)})")
            out.append({"sample": label, "weather_measure": w, "spearman_rho": round(rho, 3), "n": len(pairs)})
    with open(ROOT / "outputs/first_look_summary.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(out[0]))
        wr.writeheader()
        wr.writerows(out)
    print("\nsaved outputs/first_look_summary.csv")

    print("\nNational picture by winter (soums in analysis): median snow anomaly vs total deaths")
    for y in range(2012, 2026):
        rs = [r for r in inan if r["year"] == str(y)]
        snow = sorted(num(r["w_snow_anom_cm"]) for r in rs)
        deaths = sum(num(r["total_adult_losses"]) or 0 for r in rs)
        start = sum(num(r["total_head_start"]) or 0 for r in rs)
        spf = sorted(num(r["sp_snowfall_pct_normal"]) for r in rs if r["sp_snowfall_pct_normal"] != "")
        spt = sorted(num(r["sp_temp_anom_c"]) for r in rs if r["sp_temp_anom_c"] != "")
        soil = sorted(num(r["a_soil_moist_pct_normal"]) for r in rs if r.get("a_soil_moist_pct_normal", "") != "")
        dens = sorted(num(r["w_snow_density_anom"]) for r in rs if r.get("w_snow_density_anom", "") != "")
        print(f"  {y-1}/{str(y)[2:]}: median winter snow {snow[len(snow)//2]:+5.1f} cm | "
              f"spring snowfall {spf[len(spf)//2]:4.0f}% | spring temp {spt[len(spt)//2]:+4.1f} C | "
              f"autumn soil {soil[len(soil)//2] if soil else float('nan'):4.0f}% | snow density {dens[len(dens)//2] if dens else float('nan'):+4.0f} | "
              f"deaths {deaths/1e6:5.2f} M ({100*deaths/start:4.1f}% of herds)")


if __name__ == "__main__":
    main()
