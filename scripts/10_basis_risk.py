"""
10_basis_risk.py  -  Part B engine: how well would a weather trigger have matched real losses?

FRAMEWORK + EXAMPLE TRIGGERS ONLY. The example triggers below are placeholders to show
how the engine works. The final triggers and thresholds are Delgerbat's decision in
Phase 3 (see DECISIONS.md). Thresholds picked after looking at these results would be
"fitted to the past", so the engine also reports a fair test (see TRAIN / TEST below).

For every soum-winter used in the analysis (in_analysis = 1, 2012-2025):
  LOSS EVENT  = the soum's death rate (all species) is at least LOSS_THRESHOLD %
                (6% and 10%, the thresholds of Mongolia's existing index insurance)
  TRIGGER     = the weather rule says "pay"
Then every soum-winter is one of four outcomes:
  hit               trigger paid, loss event happened
  missed payout     loss event happened, trigger did not pay   (worst case for herders)
  false payout      trigger paid, no loss event                 (cost for insurers)
  correct no-pay    neither
Measures (all simple shares):
  hit rate          hits / all loss events            (higher is better)
  false-payout share false payouts / all payouts       (lower is better)
  deaths covered    share of all animals that died which died in soum-winters where
                    the trigger paid (weights big disasters more; higher is better)
TRAIN / TEST: thresholds in a threshold sweep are chosen on winters 2011/12-2017/18
and then judged on 2018/19-2024/25, which they never saw.

Outputs:
  outputs/basis_risk_examples.csv   one row per trigger x loss threshold
  outputs/basis_risk_by_region.csv  the same, split by region
  outputs/basis_risk_sweep_snow.csv snow-trigger thresholds, train vs test
Association, not causation (LIMITATIONS.md). Only built-in Python.
"""
import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOSS_THRESHOLDS = [6, 10]
TRAIN_YEARS = range(2012, 2019)
TEST_YEARS = range(2019, 2026)
REGIONS = {"1": "Western", "2": "Khangai", "3": "Central", "4": "Eastern"}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ---- EXAMPLE triggers (placeholders; Delgerbat chooses the real ones in Phase 3) ----
def snow_deep(r):          # winter snow at least 5 cm deeper than the soum's normal
    v = num(r["w_snow_anom_cm"]); return v is not None and v >= 5


def cold_winter(r):        # winter at least 2 C colder than the soum's normal
    v = num(r["w_temp_anom_c"]); return v is not None and v <= -2


def snow_or_cold(r):
    return snow_deep(r) or cold_winter(r)


def dry_summer_then_snow(r):   # summer rain under 70% of normal AND snow 3+ cm above normal
    rain, snow = num(r["s_prev_summer_rain_pct_normal"]), num(r["w_snow_anom_cm"])
    return rain is not None and snow is not None and rain < 70 and snow >= 3


EXAMPLES = {
    "EXAMPLE snow >= +5 cm": snow_deep,
    "EXAMPLE winter <= -2 C": cold_winter,
    "EXAMPLE snow >= +5 cm OR winter <= -2 C": snow_or_cold,
    "EXAMPLE summer rain < 70% AND snow >= +3 cm": dry_summer_then_snow,
}


def score(rows, trigger, loss_threshold):
    hit = miss = false = ok = 0
    dead_total = dead_paid = 0.0
    for r in rows:
        loss = num(r["total_mortality_pct"]) >= loss_threshold
        paid = trigger(r)
        dead = num(r["total_adult_losses"]) or 0
        dead_total += dead
        dead_paid += dead if paid else 0
        if paid and loss:
            hit += 1
        elif loss:
            miss += 1
        elif paid:
            false += 1
        else:
            ok += 1
    events, payouts = hit + miss, hit + false
    return {
        "soum_winters": len(rows), "loss_events": events, "payouts": payouts,
        "hits": hit, "missed_payouts": miss, "false_payouts": false, "correct_no_pay": ok,
        "hit_rate_pct": round(100 * hit / events, 1) if events else None,
        "false_payout_share_pct": round(100 * false / payouts, 1) if payouts else None,
        "deaths_covered_pct": round(100 * dead_paid / dead_total, 1) if dead_total else None,
    }


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"saved {path.relative_to(ROOT)}")


def main():
    panel = [r for r in csv.DictReader(open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv",
                                            encoding="utf-8"))
             if r["in_analysis"] == "1" and r["total_mortality_pct"] != "" and r["w_snow_anom_cm"] != ""]
    print(f"{len(panel)} soum-winters in the analysis\n")

    out = []
    for lt in LOSS_THRESHOLDS:
        print(f"Loss event = death rate >= {lt}%")
        for name, trig in EXAMPLES.items():
            s = score(panel, trig, lt)
            out.append({"trigger": name, "loss_threshold_pct": lt, **s})
            print(f"  {name:45} hit rate {s['hit_rate_pct']:5}% | missed {s['missed_payouts']:4} | "
                  f"false payouts {s['false_payout_share_pct']:5}% of payouts | deaths covered {s['deaths_covered_pct']:5}%")
        print()
    write(ROOT / "outputs/basis_risk_examples.csv", out)

    reg = []
    for code, rname in REGIONS.items():
        rows = [r for r in panel if r["aimag_code"][:1] == code]
        for name, trig in EXAMPLES.items():
            reg.append({"region": rname, "trigger": name, "loss_threshold_pct": 6, **score(rows, trig, 6)})
    write(ROOT / "outputs/basis_risk_by_region.csv", reg)
    print("\nBy region (loss event >= 6%), trigger 'snow >= +5 cm OR winter <= -2 C':")
    for r in reg:
        if r["trigger"].startswith("EXAMPLE snow >= +5 cm OR"):
            print(f"  {r['region']:8} loss events {r['loss_events']:4} | hit rate {r['hit_rate_pct']}% | "
                  f"false payouts {r['false_payout_share_pct']}% | deaths covered {r['deaths_covered_pct']}%")

    print("\nFair test: snow threshold chosen on 2011/12-2017/18, judged on 2018/19-2024/25 (loss >= 6%)")
    train = [r for r in panel if int(r["year"]) in TRAIN_YEARS]
    test = [r for r in panel if int(r["year"]) in TEST_YEARS]
    sweep, best = [], None
    for x in [1, 2, 3, 4, 5, 6, 8, 10, 12, 15]:
        trig = lambda r, x=x: (num(r["w_snow_anom_cm"]) or -99) >= x
        a, b = score(train, trig, 6), score(test, trig, 6)
        bal = (a["hit_rate_pct"] or 0) - (a["false_payout_share_pct"] or 0)
        sweep.append({"snow_anom_threshold_cm": x, "train_hit_rate_pct": a["hit_rate_pct"],
                      "train_false_payout_share_pct": a["false_payout_share_pct"],
                      "test_hit_rate_pct": b["hit_rate_pct"],
                      "test_false_payout_share_pct": b["false_payout_share_pct"],
                      "test_deaths_covered_pct": b["deaths_covered_pct"]})
        if best is None or bal > best[0]:
            best = (bal, x, a, b)
    write(ROOT / "outputs/basis_risk_sweep_snow.csv", sweep)
    _, x, a, b = best
    print(f"  best on training years (hit rate minus false-payout share): snow >= +{x} cm")
    print(f"    training: hit rate {a['hit_rate_pct']}%, false payouts {a['false_payout_share_pct']}%")
    print(f"    test:     hit rate {b['hit_rate_pct']}%, false payouts {b['false_payout_share_pct']}%, "
          f"deaths covered {b['deaths_covered_pct']}%")


if __name__ == "__main__":
    main()
