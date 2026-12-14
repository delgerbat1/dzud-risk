"""
21_threshold_5pct.py - What would the 2026 rule change (first threshold 6% -> 5%) have meant in past winters?

Plain English:
  The insurance law pays herders when their soum's adult death rate for a species passes a threshold:
      payout = insured value x (soum death rate - threshold)      (law art. 4.1.1)
  The government lowered the threshold from 6% to 5% on 4 Feb 2026 for 2026-2028 (docs/insurance_scheme_notes.md).
  This script replays winters 2011/12-2024/25 with BOTH thresholds, holding everything else as it really was
  (who was insured, how much premium they paid), and reports for each winter:
    - how many soum x species cases pass each threshold,
    - estimated payout at 6% and at 5% (by species, same method as scripts/20_insurance_uptake.py),
    - payouts / premiums collected ("loss ratio") at each threshold.
  It also reports how many soum-winters had a death rate between 5% and 6% (the newly covered band).

Important limits (LIMITATIONS L22): premiums are held at their historical level; in reality the premium rate may be
raised with a lower threshold (not public). Herders might also buy more insurance. Insured value per soum is
estimated from premiums with one national rate (L21). So this is "what the same policies would have paid", not a
forecast.

Inputs : data/processed/soum_panel_with_weather_2012_2025.csv, data/processed/insurance_uptake_2010_2025.csv
Output : outputs/threshold_5pct_vs_6pct.csv, outputs/threshold_5pct_vs_6pct_totals.csv
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANEL = os.path.join(ROOT, "data", "processed", "soum_panel_with_weather_2012_2025.csv")
UPTAKE = os.path.join(ROOT, "data", "processed", "insurance_uptake_2010_2025.csv")
OUT = os.path.join(ROOT, "outputs", "threshold_5pct_vs_6pct.csv")
RATE = 4965484303 / 149082650669.64          # same national premium rate as script 20 (2023, parliament study)
SU = {"horse": 7, "cattle": 6, "camel": 5, "sheep": 1, "goat": 0.9}   # UNVERIFIED sheep-unit factors (D30)
THRESHOLDS = (6, 5)


def num(x):
    return float(x) if x not in ("", None) else None


def main():
    ins = {(r["code"], int(r["policy_year"])): r for r in csv.DictReader(open(UPTAKE, encoding="utf-8"))
           if r["level"] == "soum"}
    panel = [r for r in csv.DictReader(open(PANEL, encoding="utf-8")) if r["is_ulaanbaatar"] == "0"]
    rows = []
    tot = {t: 0.0 for t in THRESHOLDS}; tot_prem = 0.0
    for Y in sorted({int(r["year"]) for r in panel}):
        pay = {t: 0.0 for t in THRESHOLDS}; cases = {t: 0 for t in THRESHOLDS}
        soums_hit = {t: 0 for t in THRESHOLDS}; band = 0; prem = 0.0; n = 0
        for r in panel:
            if int(r["year"]) != Y:
                continue
            i = ins.get((r["code"], Y - 1))            # policies bought the year before cover this winter
            if not i or not i["premium_thousand_mnt"]:
                continue
            n += 1
            p = float(i["premium_thousand_mnt"]) * 1000
            prem += p
            val = p / RATE
            w = {k: (num(r[f"{k}_head_start"]) or 0) * f for k, f in SU.items()}; W = sum(w.values())
            m = num(r["total_mortality_pct"])
            if m is not None and 5 <= m < 6:
                band += 1
            for t in THRESHOLDS:
                hit = False
                for k in SU:
                    ms = num(r[f"{k}_mortality_pct"])
                    if W and ms is not None and ms > t and w[k] > 0:
                        pay[t] += val * w[k] / W * (ms - t) / 100
                        cases[t] += 1; hit = True
                soums_hit[t] += hit
        for t in THRESHOLDS:
            tot[t] += pay[t]
        tot_prem += prem
        rows.append({"panel_year": Y, "winter": f"{Y - 1}/{str(Y)[-2:]}", "soums_matched": n,
                     "premiums_bn_mnt": round(prem / 1e9, 2),
                     "soums_total_rate_5_to_6pct": band,
                     "soums_paid_6pct": soums_hit[6], "soums_paid_5pct": soums_hit[5],
                     "species_cases_6pct": cases[6], "species_cases_5pct": cases[5],
                     "payout_bn_mnt_6pct": round(pay[6] / 1e9, 2), "payout_bn_mnt_5pct": round(pay[5] / 1e9, 2),
                     "extra_bn_mnt": round((pay[5] - pay[6]) / 1e9, 2),
                     "loss_ratio_6pct": round(pay[6] / prem, 2) if prem else "",
                     "loss_ratio_5pct": round(pay[5] / prem, 2) if prem else ""})
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    print(f"Saved {os.path.relpath(OUT, ROOT)}\n")
    print(f"{'winter':8} {'soums 6%':>8} {'soums 5%':>8} {'pay 6%':>7} {'pay 5%':>7} {'extra':>6} {'LR 6%':>6} {'LR 5%':>6}")
    for o in rows:
        print(f"{o['winter']:8} {o['soums_paid_6pct']:>8} {o['soums_paid_5pct']:>8} {o['payout_bn_mnt_6pct']:>7} "
              f"{o['payout_bn_mnt_5pct']:>7} {o['extra_bn_mnt']:>6} {o['loss_ratio_6pct']:>6} {o['loss_ratio_5pct']:>6}")
    print(f"\nAll winters: payout ₮{tot[6]/1e9:.1f}bn at 6% vs ₮{tot[5]/1e9:.1f}bn at 5% "
          f"(+{100*(tot[5]-tot[6])/tot[6]:.0f}%); premiums ₮{tot_prem/1e9:.1f}bn; "
          f"loss ratio {tot[6]/tot_prem:.2f} -> {tot[5]/tot_prem:.2f}")
    # check: tiny species herds (e.g. 100 camels) can show huge death rates from NSO rounding (100-head steps)
    pn = [r for r in panel if int(r["year"]) <= 2025]
    for t in THRESHOLDS:
        a = sum(any((num(r[f"{k}_mortality_pct"]) or 0) > t for k in SU) for r in pn)
        b = sum(any((num(r[f"{k}_mortality_pct"]) or 0) > t and (num(r[f"{k}_head_start"]) or 0) >= 1000 for k in SU) for r in pn)
        print(f"Soum-winters with any species above {t}%: {a}; counting only species with 1,000+ head: {b}")
    pd24 = {}
    with open(OUT.replace(".csv", "_totals.csv"), "w", newline="", encoding="utf-8") as f2:
        wt = csv.writer(f2); wt.writerow(["measure", "value"])
        wt.writerow(["payout_bn_mnt_6pct_all", round(tot[6] / 1e9, 3)]); wt.writerow(["payout_bn_mnt_5pct_all", round(tot[5] / 1e9, 3)])
        wt.writerow(["payout_increase_pct_all", round(100 * (tot[5] - tot[6]) / tot[6], 2)])
        wt.writerow(["premiums_bn_mnt_all", round(tot_prem / 1e9, 3)])
        wt.writerow(["loss_ratio_6pct_all", round(tot[6] / tot_prem, 3)]); wt.writerow(["loss_ratio_5pct_all", round(tot[5] / tot_prem, 3)])
        x6 = sum(o["payout_bn_mnt_6pct"] for o in rows if o["panel_year"] != 2024)   # per-winter values (rounded to 0.01bn)
        x5 = sum(o["payout_bn_mnt_5pct"] for o in rows if o["panel_year"] != 2024)
        wt.writerow(["payout_increase_pct_without_2023_24", round(100 * (x5 - x6) / x6, 2)])
        wt.writerow(["soum_winters_paid_6pct", sum(o["soums_paid_6pct"] for o in rows)])
        wt.writerow(["soum_winters_paid_5pct", sum(o["soums_paid_5pct"] for o in rows)])
    no24 = [o for o in rows if o["panel_year"] != 2024]
    a = sum(o["payout_bn_mnt_6pct"] for o in no24); b = sum(o["payout_bn_mnt_5pct"] for o in no24)
    print(f"Without 2023/24: ₮{a:.1f}bn -> ₮{b:.1f}bn (+{100*(b-a)/a:.0f}%)")


if __name__ == "__main__":
    main()
