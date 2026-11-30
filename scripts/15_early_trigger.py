"""
15_early_trigger.py  -  How EARLY can weather flag a dzud? (Phase 3, D27)

The question: a payout or fodder delivery is most useful BEFORE animals die. So we only
let the trigger use weather that was already known on a given date:
  by 1 Oct  : the summer just ended (June-August rain and heat, August soil moisture)
  by 1 Dec  : + October-November snow depth and temperature
  by 1 Jan  : + October-December snow, November-December temperature, Oct-Dec snowfall
  by 1 Apr  : the whole winter (November-March), for comparison with D25
  by 1 Jan + herd : 1 Jan weather plus herd growth (December census; NOT weather)
For each date we try every single condition and every pair (OR / AND), choose the rule
with Delgerbat's D24/D25 method (catch >= 60% of disasters on training winters
2011/12-2017/18, fewest false payouts), then judge it on test winters 2018/19-2024/25,
on test winters without 2023/24, and on aimag winters 1970/71-2010/11.
Anomalies are against each place's 1991-2020 normal for the same months.

Input: data/processed/weather_monthly_1970_2025.csv (from 07b, run on the Mac)
Output: outputs/early_trigger_by_date.csv
Only built-in Python. Association, not causation.
"""
import csv
import itertools
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGET, LOSS = 60, 6
TRAIN, TEST = range(2012, 2019), range(2019, 2026)
NORMAL = range(1991, 2021)


def f(x):
    return float(x) if x not in ("", None) else None


def months(Y, spec):
    """spec like [(-1, 6), (-1, 7)] -> ['Y-1-06', 'Y-1-07']"""
    return [f"{Y + dy}-{m:02d}" for dy, m in spec]


JJA = [(-1, 6), (-1, 7), (-1, 8)]
FEATURES = {   # name: (variable, months, how, kind)  kind: 'pct' of normal or 'anom' difference
    "rain_JJA_pct": ("precip_mm", JJA, "sum", "pct"),
    "heat_JJA_anom": ("temp_c", JJA, "mean", "anom"),
    "soil_Aug_pct": ("soil_moisture_m3m3", [(-1, 8)], "mean", "pct"),
    "snow_ON_anom": ("snow_depth_cm", [(-1, 10), (-1, 11)], "mean", "anom"),
    "temp_ON_anom": ("temp_c", [(-1, 10), (-1, 11)], "mean", "anom"),
    "snow_OND_anom": ("snow_depth_cm", [(-1, 10), (-1, 11), (-1, 12)], "mean", "anom"),
    "temp_ND_anom": ("temp_c", [(-1, 11), (-1, 12)], "mean", "anom"),
    "snowfall_OND_pct": ("snowfall_mm_we", [(-1, 10), (-1, 11), (-1, 12)], "sum", "pct"),
    "snow_NM_anom": ("snow_depth_cm", [(-1, 11), (-1, 12), (0, 1), (0, 2), (0, 3)], "mean", "anom"),
    "temp_NM_anom": ("temp_c", [(-1, 11), (-1, 12), (0, 1), (0, 2), (0, 3)], "mean", "anom"),
}
DATES = {
    "by 1 Oct": ["rain_JJA_pct", "heat_JJA_anom", "soil_Aug_pct"],
    "by 1 Dec": ["rain_JJA_pct", "heat_JJA_anom", "soil_Aug_pct", "snow_ON_anom", "temp_ON_anom"],
    "by 1 Jan": ["rain_JJA_pct", "heat_JJA_anom", "soil_Aug_pct", "snow_OND_anom", "temp_ND_anom", "snowfall_OND_pct"],
    "by 1 Jan + herd": ["rain_JJA_pct", "heat_JJA_anom", "soil_Aug_pct", "snow_OND_anom", "temp_ND_anom", "snowfall_OND_pct", "herd_growth"],
    "by 1 Apr (whole winter)": ["rain_JJA_pct", "heat_JJA_anom", "soil_Aug_pct", "snow_NM_anom", "temp_NM_anom"],
}
CUTS = {  # direction, thresholds
    "rain_JJA_pct": ("<", [100, 90, 80, 70, 60, 50]),
    "heat_JJA_anom": (">=", [0, 0.5, 1, 1.5, 2]),
    "soil_Aug_pct": ("<", [100, 90, 80, 70]),
    "snow_ON_anom": (">=", [0, 0.5, 1, 2, 3, 5]),
    "temp_ON_anom": ("<=", [0, -0.5, -1, -2, -3]),
    "snow_OND_anom": (">=", [0, 1, 2, 3, 4, 6]),
    "temp_ND_anom": ("<=", [0, -0.5, -1, -2, -3]),
    "snowfall_OND_pct": (">=", [110, 130, 150, 200]),
    "snow_NM_anom": (">=", [0, 1, 2, 3, 4, 5, 6, 8]),
    "temp_NM_anom": ("<=", [0, -0.5, -1, -2, -3]),
    "herd_growth": (">=", [1.0, 1.05, 1.1, 1.15]),
}


def load_weather():
    w = defaultdict(dict)
    with open(ROOT / "data/processed/weather_monthly_1970_2025.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            w[(r["level"], r["code"])][r["month"]] = r
    return w


def raw_feature(s, Y, name):
    var, spec, how, _ = FEATURES[name]
    vals = [f(s.get(m, {}).get(var)) for m in months(Y, spec)]
    if any(v is None for v in vals):
        return None
    return sum(vals) if how == "sum" else sum(vals) / len(vals)


def features_for(s, Y, normals):
    out = {}
    for name, (_, _, _, kind) in FEATURES.items():
        v, n = raw_feature(s, Y, name), normals.get(name)
        if v is None or n is None:
            out[name] = None
        elif kind == "pct":
            out[name] = 100 * v / n if n else None
        else:
            out[name] = v - n
    return out


def normals_for(s):
    res = {}
    for name in FEATURES:
        vals = [raw_feature(s, Y, name) for Y in NORMAL]
        vals = [v for v in vals if v is not None]
        res[name] = sum(vals) / len(vals) if len(vals) >= 25 else None
    return res


def build_rows(level, panel_path, weather, keep):
    rows, norm_cache, prev_herd = [], {}, {}
    with open(ROOT / panel_path, encoding="utf-8") as fh:
        panel = sorted(csv.DictReader(fh), key=lambda r: (r["code"], int(r["year"])))
    for r in panel:
        hs = f(r["total_head_start"])
        growth = hs / prev_herd[r["code"]] if hs and prev_herd.get(r["code"]) else None
        prev_herd[r["code"]] = hs
        if not keep(r):
            continue
        s = weather.get((level, r["code"]))
        if s is None:
            continue
        if r["code"] not in norm_cache:
            norm_cache[r["code"]] = normals_for(s)
        feat = features_for(s, int(r["year"]), norm_cache[r["code"]])
        feat["herd_growth"] = growth
        rows.append({"code": r["code"], "year": int(r["year"]), "region": r.get("aimag_code", r["code"])[:1],
                     "mort": f(r["total_mortality_pct"]), "dead": f(r["total_adult_losses"]) or 0, **feat})
    return rows


def cond_test(name, op, c):
    def t(row):
        v = row[name]
        if v is None:
            return False
        return v < c if op == "<" else v >= c if op == ">=" else v <= c
    return t


def mask(rows, fn):
    m = 0
    for i, r in enumerate(rows):
        if fn(r):
            m |= 1 << i
    return m


def stats(rows, fn):
    hit = miss = false = 0
    dead = dead_paid = 0.0
    for r in rows:
        d, p = r["mort"] >= LOSS, fn(r)
        hit += d and p; miss += d and not p; false += p and not d
        dead += r["dead"]; dead_paid += r["dead"] if p else 0
    ev, pay = hit + miss, hit + false
    return {"disasters": ev, "caught_pct": round(100 * hit / ev, 1) if ev else None,
            "false_share_pct": round(100 * false / pay, 1) if pay else None,
            "pays_in_pct": round(100 * pay / len(rows), 1) if rows else None,
            "deaths_covered_pct": round(100 * dead_paid / dead, 1) if dead else None}


def main():
    weather = load_weather()
    soum = build_rows("soum", "data/processed/soum_panel_with_weather_2012_2025.csv", weather,
                      lambda r: r["in_analysis"] == "1" and r["total_mortality_pct"] != "")
    aim = build_rows("aimag", "data/processed/aimag_panel_with_weather_1971_2025.csv", weather,
                     lambda r: r["total_mortality_pct"] != "" and not r["code"].startswith("5"))  # 5 = Ulaanbaatar (NSO region code)
    train = [r for r in soum if r["year"] in TRAIN]
    test = [r for r in soum if r["year"] in TEST]
    test_no24 = [r for r in test if r["year"] != 2024]
    old = [r for r in aim if r["year"] <= 2011]
    print(f"soum-winters: train {len(train)}, test {len(test)}; aimag winters 1971-2011: {len(old)}\n")
    dis = mask(train, lambda r: r["mort"] >= LOSS)
    n_dis = bin(dis).count("1")
    out = []
    for date, feats in DATES.items():
        conds = []
        for name in feats:
            op, cuts = CUTS[name]
            for c in cuts:
                fn = cond_test(name, op, c)
                conds.append((f"{name} {op} {c}", fn, mask(train, fn), name))
        cands = [(lab, fn, m) for lab, fn, m, _ in conds]
        for (la, fa, ma, na), (lb, fb, mb, nb) in itertools.combinations(conds, 2):
            if na == nb:
                continue
            cands.append((f"{la} OR {lb}", (lambda r, fa=fa, fb=fb: fa(r) or fb(r)), ma | mb))
            cands.append((f"{la} AND {lb}", (lambda r, fa=fa, fb=fb: fa(r) and fb(r)), ma & mb))
        best, best_key, top = None, None, None
        for lab, fn, m in cands:
            pay = bin(m).count("1")
            hit = bin(m & dis).count("1")
            rate = 100 * hit / n_dis
            false_share = 100 * (pay - hit) / pay if pay else 100
            if top is None or rate > top[0]:
                top = (rate, lab)
            if rate >= TARGET and (best_key is None or (false_share, -rate) < best_key):
                best, best_key = (lab, fn), (false_share, -rate)
        if best is None:
            print(f"{date}: no rule reaches {TARGET}% on training (best possible {top[0]:.1f}%: {top[1]})\n")
            out.append({"date": date, "chosen_rule": f"none reaches {TARGET}% (max {top[0]:.1f}%)"})
            continue
        lab, fn = best
        row = {"date": date, "chosen_rule": lab, "candidates": len(cands)}
        for tag, rows in (("train", train), ("test", test), ("test_no_2023_24", test_no24), ("aimag_1971_2011", old)):
            for k, v in stats(rows, fn).items():
                row[f"{tag}_{k}"] = v
        out.append(row)
        print(f"{date}  ({len(cands)} rules tried)\n  rule: {lab}")
        for tag in ("train", "test", "test_no_2023_24", "aimag_1971_2011"):
            print(f"  {tag:16} caught {row[tag+'_caught_pct']}% of {row[tag+'_disasters']} | false {row[tag+'_false_share_pct']}% "
                  f"| pays in {row[tag+'_pays_in_pct']}% | deaths covered {row[tag+'_deaths_covered_pct']}%")
        print()
    keys = list(dict.fromkeys(k for r in out for k in r))
    with open(ROOT / "outputs/early_trigger_by_date.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(out)
    print("saved outputs/early_trigger_by_date.csv")


if __name__ == "__main__":
    main()
