"""
13_trigger_search.py  -  Option B (D24): "catch at least Y% of disasters, with the fewest false payouts"

Plain English: we try many simple weather rules (one measure, or two joined by OR / AND),
each with several cut-offs. On the TRAINING winters (2011/12-2017/18) we keep only rules
that caught at least Y% of disasters, and among those pick the one with the lowest
false-payout share. Then we judge that rule on the TEST winters (2018/19-2024/25),
which played no part in choosing it. Disaster = all-animal death rate >= 6%.

Output: outputs/trigger_search_targets.csv (one row per target Y)
Only built-in Python. Uses the scoring from 10_basis_risk.py.
"""
import csv
import importlib.util
import itertools
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("engine", ROOT / "scripts/10_basis_risk.py")
engine = importlib.util.module_from_spec(spec); spec.loader.exec_module(engine)
num = engine.num
TARGETS = [40, 50, 60, 70, 80]
LOSS = 6

# Single weather conditions: (label, column, direction, cut-offs)
CONDS = []
for c in [0, 1, 2, 3, 4, 5, 6, 8, 10]:
    CONDS.append((f"snow >= +{c} cm vs normal", "w_snow_anom_cm", ">=", c))
for c in [0, -0.5, -1, -1.5, -2, -3]:
    CONDS.append((f"winter temp <= {c} C vs normal", "w_temp_anom_c", "<=", c))
for c in [100, 90, 80, 70, 60, 50]:
    CONDS.append((f"summer rain < {c}% of normal", "s_prev_summer_rain_pct_normal", "<", c))


def make(cond):
    _, col, op, c = cond
    def f(r):
        v = num(r[col])
        if v is None:
            return False
        return v >= c if op == ">=" else v <= c if op == "<=" else v < c
    return f


def candidates():
    for c in CONDS:
        yield c[0], make(c)
    for a, b in itertools.combinations(CONDS, 2):
        if a[1] == b[1]:
            continue
        fa, fb = make(a), make(b)
        yield f"{a[0]} OR {b[0]}", (lambda r, fa=fa, fb=fb: fa(r) or fb(r))
        yield f"{a[0]} AND {b[0]}", (lambda r, fa=fa, fb=fb: fa(r) and fb(r))


def main():
    with open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8") as fh:
        panel = [r for r in csv.DictReader(fh) if r["in_analysis"] == "1" and r["w_snow_anom_cm"] != ""]
    train = [r for r in panel if int(r["year"]) in engine.TRAIN_YEARS]
    test = [r for r in panel if int(r["year"]) in engine.TEST_YEARS]
    scored = [(name, f, engine.score(train, f, LOSS)) for name, f in candidates()]
    print(f"{len(scored)} candidate rules tried on {len(train)} training soum-winters\n")
    out = []
    for y in TARGETS:
        ok = [s for s in scored if (s[2]["hit_rate_pct"] or 0) >= y]
        if not ok:
            print(f"Target {y}%: no rule reaches it"); continue
        name, f, a = min(ok, key=lambda s: (s[2]["false_payout_share_pct"], -s[2]["hit_rate_pct"]))
        b = engine.score(test, f, LOSS)
        out.append({"target_hit_rate_pct": y, "chosen_rule": name,
                    "train_hit_rate_pct": a["hit_rate_pct"], "train_false_payout_share_pct": a["false_payout_share_pct"],
                    "train_payout_share_of_soum_winters_pct": round(100 * a["payouts"] / a["soum_winters"], 1),
                    "test_hit_rate_pct": b["hit_rate_pct"], "test_false_payout_share_pct": b["false_payout_share_pct"],
                    "test_payout_share_of_soum_winters_pct": round(100 * b["payouts"] / b["soum_winters"], 1),
                    "test_missed_payouts": b["missed_payouts"], "test_deaths_covered_pct": b["deaths_covered_pct"]})
        o = out[-1]
        print(f"Target: catch >= {y}% of disasters\n  rule: {name}\n"
              f"  training: caught {o['train_hit_rate_pct']}%, false payouts {o['train_false_payout_share_pct']}%, pays in {o['train_payout_share_of_soum_winters_pct']}% of soum-winters\n"
              f"  TEST:     caught {o['test_hit_rate_pct']}%, false payouts {o['test_false_payout_share_pct']}%, pays in {o['test_payout_share_of_soum_winters_pct']}% of soum-winters, deaths covered {o['test_deaths_covered_pct']}%\n")
    engine.write(ROOT / "outputs/trigger_search_targets.csv", out)


if __name__ == "__main__":
    main()
