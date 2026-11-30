"""
17_robustness.py  -  do the main trigger results survive different data choices? (D29)

Re-scores the chosen rule (D25: snow >= +4 cm vs normal OR previous summer rain < 70%)
under each alternative choice and compares with the main result:
  1. Drop 2011/12 and 2012/13 (NSO published those soum counts rounded; flag_rounded_2012_2013),
     and also 2013/14, whose starting herd is the rounded end-2013 count (L20).
  2. Drop soum-winters flagged as "very few deaths" (flag_very_low_deaths).
  3. Count only NON-DISEASE deaths: (adult losses - disease deaths) / herd. Disease deaths
     are not caused by weather, so they blur the test. (Disease table may cover young
     animals too; rows where disease > losses are set to 0 non-disease deaths and counted.)
  4. Leave one winter out: score the rule 14 times, each time without one winter,
     to see how much any single winter drives the result.
Output: outputs/robustness_chosen_trigger.csv. Only built-in Python.
"""
import csv
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("c", ROOT / "scripts/14_chosen_trigger.py")
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
num, score, rule = c.num, c.engine.score, c.rule


def main():
    with open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8") as fh:
        base = [r for r in csv.DictReader(fh) if r["in_analysis"] == "1" and r["w_snow_anom_cm"] != "" and r["total_mortality_pct"] != ""]
    out = []

    def add(label, rows, note=""):
        s = score(rows, rule, 6)
        out.append({"check": label, "note": note, **s})
        print(f"  {label:44} n {s['soum_winters']:4} | disasters {s['loss_events']:3} | caught {s['hit_rate_pct']}% | false {s['false_payout_share_pct']}% | deaths covered {s['deaths_covered_pct']}%")

    print("Chosen rule (D25), disaster = 6%+ died")
    add("main result", base)
    add("without 2011/12 and 2012/13 (rounded)", [r for r in base if r["flag_rounded_2012_2013"] != "1"])
    add("without 2011/12-2013/14 (rounded herd counts)", [r for r in base if int(r["year"]) >= 2015])
    add("without very-low-death flags", [r for r in base if r["flag_very_low_deaths"] != "1"])
    nd, over = [], 0
    for r in base:
        loss, dis, herd = num(r["total_adult_losses"]), num(r["total_disease_deaths"]) or 0, num(r["total_head_start"])
        if dis > loss:
            over += 1
        nond = max(loss - dis, 0)
        nd.append({**r, "total_mortality_pct": str(100 * nond / herd if herd else 0), "total_adult_losses": str(nond)})
    add("non-disease deaths only", nd, f"{over} rows had disease > losses (set to 0)")
    tot_l = sum(num(r["total_adult_losses"]) for r in base)
    tot_d = sum(num(r["total_disease_deaths"]) or 0 for r in base)
    print(f"    (disease deaths = {100*tot_d/tot_l:.1f}% of adult losses in these rows; {over} rows with disease > losses)")

    print("\nLeave one winter out:")
    rates = []
    for y in sorted({r["year"] for r in base}):
        s = score([r for r in base if r["year"] != y], rule, 6)
        rates.append((s["hit_rate_pct"], y))
        out.append({"check": f"without winter ending {y}", "note": "", **s})
    lo, hi = min(rates), max(rates)
    print(f"  caught ranges from {lo[0]}% (without {int(lo[1])-1}/{lo[1][2:]}) to {hi[0]}% (without {int(hi[1])-1}/{hi[1][2:]})")

    with open(ROOT / "outputs/robustness_chosen_trigger.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print("saved outputs/robustness_chosen_trigger.csv")


if __name__ == "__main__":
    main()
