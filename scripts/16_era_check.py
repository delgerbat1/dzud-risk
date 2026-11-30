"""
16_era_check.py  -  Why do the triggers work worse before 2012? (L17, D28)

Three checks, all at AIMAG level so every era is measured the same way:
  1. Correlation (Spearman) of the death rate with each weather measure, by era:
     1970/71-1989/90, 1990/91-2010/11, 2011/12-2024/25.
  2. The weather in the big dzud winters (average over the aimags where 6%+ died).
  3. Rules fixed from theory, scored by era:
     C  D25 rule: dry summer OR Nov-Mar snow >= +4 cm
     D  UN definition (drought + snow + cold): C OR Nov-Mar temperature <= -2 C vs normal
     E  the same, known by 1 Jan: dry summer OR Oct-Dec snow >= +4 cm OR Nov-Dec temp <= -2 C
     (soum level 2011/12-2024/25 is shown too).
Outputs: outputs/era_correlations.csv, outputs/era_big_dzuds.csv, outputs/era_rules.csv
Only built-in Python. Association, not causation.
"""
import csv
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(n, f):
    s = importlib.util.spec_from_file_location(n, ROOT / "scripts" / f)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


e = load("e", "15_early_trigger.py")
look = load("look", "09_first_look.py")
ERAS = [("1970/71-1989/90", 1971, 1990), ("1990/91-2010/11", 1991, 2011), ("2011/12-2024/25", 2012, 2025)]
MEASURES = ["rain_JJA_pct", "heat_JJA_anom", "soil_Aug_pct", "snow_OND_anom", "snow_NM_anom", "temp_ND_anom", "temp_NM_anom"]
BIG = [1977, 1984, 1993, 2000, 2001, 2002, 2010, 2016, 2018, 2021, 2023, 2024]
dry = lambda r: r["rain_JJA_pct"] is not None and r["rain_JJA_pct"] < 70
ge = lambda r, k, c: r[k] is not None and r[k] >= c
le = lambda r, k, c: r[k] is not None and r[k] <= c
RULES = {
    "C D25: dry summer OR snow >= +4 cm": lambda r: dry(r) or ge(r, "snow_NM_anom", 4),
    "D UN definition: C OR winter temp <= -2 C": lambda r: dry(r) or ge(r, "snow_NM_anom", 4) or le(r, "temp_NM_anom", -2),
    "E UN definition known by 1 Jan": lambda r: dry(r) or ge(r, "snow_OND_anom", 4) or le(r, "temp_ND_anom", -2),
}


def save(name, rows):
    with open(ROOT / "outputs" / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"saved outputs/{name}")


def main():
    w = e.load_weather()
    aim = e.build_rows("aimag", "data/processed/aimag_panel_with_weather_1971_2025.csv", w,
                       lambda r: r["total_mortality_pct"] != "" and not r["code"].startswith("5"))  # 5 = Ulaanbaatar (NSO region code)
    soum = e.build_rows("soum", "data/processed/soum_panel_with_weather_2012_2025.csv", w,
                        lambda r: r["in_analysis"] == "1" and r["total_mortality_pct"] != "")

    corr = []
    print("1. Spearman correlation, aimag death rate vs weather")
    for label, lo, hi in ERAS:
        rows = [r for r in aim if lo <= r["year"] <= hi]
        line = []
        for k in MEASURES:
            pr = [(r[k], r["mort"]) for r in rows if r[k] is not None]
            rho = look.spearman([a for a, _ in pr], [b for _, b in pr])
            corr.append({"era": label, "measure": k, "spearman_rho": round(rho, 3), "n": len(pr)})
            line.append(f"{k} {rho:+.2f}")
        print(f"  {label}: " + " | ".join(line))
    save("era_correlations.csv", corr)

    big = []
    print("\n2. Weather in disaster aimags (6%+ died), big dzud winters")
    for y in BIG:
        d = [r for r in aim if r["year"] == y and r["mort"] >= 6]
        if not d:
            continue
        avg = lambda k: round(sum(r[k] for r in d if r[k] is not None) / max(1, sum(r[k] is not None for r in d)), 1)
        row = {"winter": f"{y-1}/{str(y)[2:]}", "disaster_aimags": len(d), **{k: avg(k) for k in MEASURES}}
        big.append(row)
        print(f"  {row['winter']} ({len(d):2}): summer rain {row['rain_JJA_pct']}% | Nov-Mar snow {row['snow_NM_anom']:+} cm | Nov-Mar temp {row['temp_NM_anom']:+} C")
    save("era_big_dzuds.csv", big)

    res = []
    print("\n3. Rules fixed from theory, by era")
    periods = [(f"aimag {l}", [r for r in aim if lo <= r["year"] <= hi]) for l, lo, hi in ERAS]
    periods += [("soum 2011/12-2024/25", soum), ("soum without 2023/24", [r for r in soum if r["year"] != 2024])]
    for name, fn in RULES.items():
        print(f"  {name}")
        for p, rows in periods:
            s = e.stats(rows, fn)
            res.append({"rule": name, "period": p, **s})
            print(f"    {p:26} caught {s['caught_pct']}% of {s['disasters']} | false {s['false_share_pct']}% | pays in {s['pays_in_pct']}%")
    save("era_rules.csv", res)


if __name__ == "__main__":
    main()
