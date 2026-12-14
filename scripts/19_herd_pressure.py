"""
19_herd_pressure.py  -  Do bigger herds make dry summers more deadly? (tests D28 explanation a)

Idea in plain English: a dry summer grows less grass. If a place has many more animals
than usual, the same dry summer leaves each animal with less to eat, so it should hurt more.
Measures:
  herd_ratio = herd at the start of the winter (in sheep units) / that place's own average
               herd over a reference period. 1.2 means 20% more animals than usual there.
               Reference: 1991-2020 at aimag level, 2012-2025 at soum level (soum data start 2012).
  Sheep units (UNVERIFIED official factors): horse 7, cattle 6, camel 5, sheep 1, goat 0.9.
  Check: the same tests with cattle = 5 and with plain head counts.
Tests:
  1. Correlation of death rate with herd_ratio, by era.
  2. Correlation of death rate with summer rain, separately for "more animals than usual"
     (herd_ratio above the era median) and "fewer" winters. If dry summers matter more when
     herds are large, explanation (a) gains support.
  3. National herd in sheep units by decade.
Output: outputs/herd_pressure.csv. Only built-in Python. Association, not causation.
"""
import csv
import importlib.util
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
FACTORS = {"main": {"horse": 7, "cattle": 6, "camel": 5, "sheep": 1, "goat": 0.9},
           "cattle=5": {"horse": 7, "cattle": 5, "camel": 5, "sheep": 1, "goat": 0.9},
           "head counts": {"horse": 1, "cattle": 1, "camel": 1, "sheep": 1, "goat": 1}}


def load(n, f):
    s = importlib.util.spec_from_file_location(n, ROOT / "scripts" / f)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


look = load("look", "09_first_look.py")


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def su(r, fac):
    vals = [f(r[f"{k}_head_start"]) for k in fac]
    return None if None in vals else sum(v * fac[k] for v, k in zip(vals, fac))


def rho(pairs):
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    return (round(look.spearman([a for a, _ in pairs], [b for _, b in pairs]), 3), len(pairs)) if len(pairs) > 20 else (None, len(pairs))


def add_ratio(rows, fac, ref):
    mean = defaultdict(list)
    for r in rows:
        r["_su"] = su(r, fac)
        if r["_su"] and int(r["year"]) in ref:
            mean[r["code"]].append(r["_su"])
    for r in rows:
        m = mean.get(r["code"])
        r["_ratio"] = r["_su"] / (sum(m) / len(m)) if r["_su"] and m else None


def main():
    with open(ROOT / "data/processed/aimag_panel_with_weather_1971_2025.csv", encoding="utf-8") as fh:
        aim = [r for r in csv.DictReader(fh) if not r["code"].startswith("5") and r["total_mortality_pct"] != ""]
    with open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8") as fh:
        soum = [r for r in csv.DictReader(fh) if r["in_analysis"] == "1"]
    eras = [("aimag 1970/71-1989/90", aim, 1971, 1990), ("aimag 1990/91-2010/11", aim, 1991, 2011),
            ("aimag 2011/12-2024/25", aim, 2012, 2025), ("soum 2011/12-2024/25", soum, 2012, 2025)]
    out = []
    for fname, fac in FACTORS.items():
        add_ratio(aim, fac, range(1991, 2021))
        add_ratio(soum, fac, range(2012, 2026))
        print(f"\n=== {fname} ===")
        for label, rows, lo, hi in eras:
            sub = [r for r in rows if lo <= int(r["year"]) <= hi and r["_ratio"] is not None]
            med = sorted(r["_ratio"] for r in sub)[len(sub) // 2]
            r_herd = rho([(r["_ratio"], f(r["total_mortality_pct"])) for r in sub])
            hi_rows = [r for r in sub if r["_ratio"] > med]
            lo_rows = [r for r in sub if r["_ratio"] <= med]
            r_rain_hi = rho([(f(r["s_prev_summer_rain_pct_normal"]), f(r["total_mortality_pct"])) for r in hi_rows])
            r_rain_lo = rho([(f(r["s_prev_summer_rain_pct_normal"]), f(r["total_mortality_pct"])) for r in lo_rows])
            dry_hi = [f(r["total_mortality_pct"]) for r in hi_rows if (f(r["s_prev_summer_rain_pct_normal"]) or 999) < 70]
            dry_lo = [f(r["total_mortality_pct"]) for r in lo_rows if (f(r["s_prev_summer_rain_pct_normal"]) or 999) < 70]
            mdn = lambda v: round(sorted(v)[len(v) // 2], 1) if v else None
            row = {"factors": fname, "sample": label, "n": len(sub), "median_herd_ratio": round(med, 2),
                   "rho_deaths_vs_herd_ratio": r_herd[0],
                   "rho_deaths_vs_rain_MORE_animals": r_rain_hi[0], "n_more": r_rain_hi[1],
                   "rho_deaths_vs_rain_FEWER_animals": r_rain_lo[0], "n_fewer": r_rain_lo[1],
                   "median_deaths_dry_summer_MORE_animals": mdn(dry_hi), "n_dry_more": len(dry_hi),
                   "median_deaths_dry_summer_FEWER_animals": mdn(dry_lo), "n_dry_fewer": len(dry_lo)}
            out.append(row)
            print(f"  {label:24} deaths vs herd ratio {r_herd[0]} | deaths vs rain: more animals {r_rain_hi[0]} "
                  f"(n {r_rain_hi[1]}), fewer {r_rain_lo[0]} (n {r_rain_lo[1]}) | median deaths after dry summer: "
                  f"more animals {row['median_deaths_dry_summer_MORE_animals']}% (n {len(dry_hi)}), fewer {row['median_deaths_dry_summer_FEWER_animals']}% (n {len(dry_lo)})")
    nat = defaultdict(list)
    add_ratio(aim, FACTORS["main"], range(1991, 2021))
    for r in aim:
        if r["_su"]:
            nat[int(r["year"])].append(r["_su"])
    print("\nNational herd (excl. Ulaanbaatar), million sheep units, decade averages:")
    for d in range(1970, 2030, 10):
        ys = [sum(v) for y, v in nat.items() if d <= y < d + 10]
        if ys:
            print(f"  {d}s: {sum(ys) / len(ys) / 1e6:.1f}")
    with open(ROOT / "outputs/herd_pressure.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print("saved outputs/herd_pressure.csv")


if __name__ == "__main__":
    main()
