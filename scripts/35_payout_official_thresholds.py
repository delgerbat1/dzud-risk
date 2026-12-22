"""35_payout_official_thresholds.py - replay past payouts with the OFFICIAL thresholds (D61).

What it does, in plain words:
  Scripts 20 and 21 estimated what the insurance should have paid using one threshold for the
  whole country (6%, or 5%). We now have the real thresholds for every soum and year
  (data/processed/insurance_thresholds_2015_2028.csv, from the government resolutions).
  This script repeats the same calculation with the real thresholds, winter by winter:
      payout = insured value x (soum death rate of a species - first threshold)
  split into the part insurers carry (between the first and second threshold) and the part
  the state reinsurer carries (above the second threshold, law art. 11.1).
  Everything else (who was insured, premiums, the UNVERIFIED species split) is exactly as in
  scripts 20/21, so the only change is the threshold. It compares the result with the amounts
  actually paid where those are published (outputs/insurance_reality_check.csv).
Output: outputs/payout_official_thresholds.csv
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
RATE = 4965484303 / 149082650669.64          # same national premium rate as scripts 20/21
SU = {"horse": 7, "cattle": 6, "camel": 5, "sheep": 1, "goat": 0.9}   # UNVERIFIED sheep-unit factors (D30)


def num(x):
    return float(x) if x not in ("", None) else None


def main():
    ins = {(r["code"], int(r["policy_year"])): r for r in csv.DictReader(open(P("data/processed/insurance_uptake_2010_2025.csv"), encoding="utf-8"))
           if r["level"] == "soum"}
    th = {(r["soum_code"], int(r["insurance_year"])): (float(r["first_threshold_pct"]), float(r["second_threshold_pct"]))
          for r in csv.DictReader(open(P("data/processed/insurance_thresholds_2015_2028.csv"), encoding="utf-8"))}
    actual = {int(r["panel_year"]): r for r in csv.DictReader(open(P("outputs/insurance_reality_check.csv"), encoding="utf-8"))}
    panel = [r for r in csv.DictReader(open(P("data/processed/soum_panel_with_weather_2012_2025.csv"), encoding="utf-8"))
             if r["is_ulaanbaatar"] == "0"]
    rows = []
    for Y in sorted({int(r["year"]) for r in panel}):
        if Y < 2015:
            continue          # no official threshold table before the 2015 resolution
        pay6 = layer1 = layer2 = pay26 = prem = 0.0; soums_paid = soums_paid6 = soums_paid26 = n = 0; no_th = 0
        for r in panel:
            if int(r["year"]) != Y:
                continue
            i = ins.get((r["code"], Y - 1))
            if not i or not i["premium_thousand_mnt"]:
                continue
            t = th.get((r["code"], Y))
            if not t:
                no_th += 1; continue
            n += 1
            t1, t2 = t
            t26 = th.get((r["code"], 2026), (None, None))[0]
            prem += float(i["premium_thousand_mnt"]) * 1000
            val = float(i["premium_thousand_mnt"]) * 1000 / RATE
            w = {k: (num(r[f"{k}_head_start"]) or 0) * f for k, f in SU.items()}; W = sum(w.values())
            hit = hit6 = hit26 = False
            for k in SU:
                ms = num(r[f"{k}_mortality_pct"])
                if not W or ms is None or w[k] <= 0:
                    continue
                share = val * w[k] / W
                if ms > t1:
                    layer1 += share * (min(ms, t2) - t1) / 100
                    layer2 += share * max(0.0, ms - t2) / 100
                    hit = True
                if ms > 6:
                    pay6 += share * (ms - 6) / 100; hit6 = True
                if t26 is not None and ms > t26:
                    pay26 += share * (ms - t26) / 100; hit26 = True
            soums_paid += hit; soums_paid6 += hit6; soums_paid26 += hit26
        a = actual.get(Y, {})
        act = num(a.get("actual_payout_bn_mnt"))
        est = (layer1 + layer2) / 1e9
        rows.append({"panel_year": Y, "winter": f"{Y - 1}/{str(Y)[-2:]}", "soums_insured_and_matched": n,
                     "soums_without_threshold": no_th,
                     "soums_paid_official": soums_paid, "soums_paid_flat_6pct": soums_paid6,
                     "est_payout_bn_mnt_official": round(est, 2),
                     "of_which_insurers_bn_mnt": round(layer1 / 1e9, 2), "of_which_state_reinsurer_bn_mnt": round(layer2 / 1e9, 2),
                     "est_payout_bn_mnt_flat_6pct": round(pay6 / 1e9, 2),
                     "soums_paid_2026_thresholds": soums_paid26, "est_payout_bn_mnt_2026_thresholds": round(pay26 / 1e9, 2),
                     "premiums_bn_mnt": round(prem / 1e9, 3),
                     "actual_payout_bn_mnt": act if act is not None else "",
                     "official_vs_actual_pct": round(100 * (est - act) / act, 1) if act else "",
                     "flat6_vs_actual_pct": round(100 * (pay6 / 1e9 - act) / act, 1) if act else "",
                     "actual_source": a.get("actual_source", "")})
    out = P("outputs", "payout_official_thresholds.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    print(f"Saved {os.path.relpath(out, ROOT)}\n")
    print(f"{'winter':8} {'paid':>5} {'paid6':>5} {'est':>6} {'ins.':>6} {'state':>6} {'flat6':>6} {'actual':>7} {'off%':>6} {'6%':>6}")
    for o in rows:
        print(f"{o['winter']:8} {o['soums_paid_official']:>5} {o['soums_paid_flat_6pct']:>5} {o['est_payout_bn_mnt_official']:>6} "
              f"{o['of_which_insurers_bn_mnt']:>6} {o['of_which_state_reinsurer_bn_mnt']:>6} {o['est_payout_bn_mnt_flat_6pct']:>6} "
              f"{str(o['actual_payout_bn_mnt']):>7} {str(o['official_vs_actual_pct']):>6} {str(o['flat6_vs_actual_pct']):>6}")
    e = sum(o["est_payout_bn_mnt_official"] for o in rows if o["panel_year"] <= 2024)
    s6 = sum(o["est_payout_bn_mnt_flat_6pct"] for o in rows if o["panel_year"] <= 2024)
    print(f"\n2014/15-2023/24 total: official thresholds {e:.1f}bn, flat 6% {s6:.1f}bn")
    A = sum(o["est_payout_bn_mnt_official"] for o in rows); B = sum(o["est_payout_bn_mnt_2026_thresholds"] for o in rows)
    Pm = sum(o["premiums_bn_mnt"] for o in rows)
    no = [o for o in rows if o["panel_year"] != 2024]
    a2 = sum(o["est_payout_bn_mnt_official"] for o in no); b2 = sum(o["est_payout_bn_mnt_2026_thresholds"] for o in no)
    r24 = next(o for o in rows if o["panel_year"] == 2024)
    tot = {"first_winter": rows[0]["winter"], "last_winter": rows[-1]["winter"],
           "est_cum_bn_official_2015_2024": round(e, 2), "est_2024_bn_official": r24["est_payout_bn_mnt_official"],
           "est_2024_bn_state_layer": r24["of_which_state_reinsurer_bn_mnt"],
           "soum_winters_paid_official": sum(o["soums_paid_official"] for o in rows),
           "soum_winters_paid_2026": sum(o["soums_paid_2026_thresholds"] for o in rows),
           "payout_bn_official_all": round(A, 2), "payout_bn_2026_all": round(B, 2),
           "payout_change_pct_all": round(100 * (B - A) / A, 1), "payout_change_pct_without_2023_24": round(100 * (b2 - a2) / a2, 1),
           "premiums_bn_all": round(Pm, 2), "per_100_premium_official": round(100 * A / Pm, 1), "per_100_premium_2026": round(100 * B / Pm, 1)}
    with open(out.replace(".csv", "_totals.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f); wr.writerow(["measure", "value"]); [wr.writerow([k, v]) for k, v in tot.items()]
    for k, v in tot.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
