"""
14_chosen_trigger.py  -  Full audit of Delgerbat's chosen trigger (D25)

THE RULE: pay a soum when, for that winter,
    snow depth (Nov-Mar average) is at least 4 cm above the soum's 1991-2020 normal
    OR the previous summer's rain was under 70% of normal.
DISASTER: the soum's adult death rate (all species) is at least 6%.

What it does, in plain English:
  A. Scores the rule on all soum-winters, on training years (used to choose it) and on
     test years (not used). Also with a 10% disaster line.
  B. Splits by region, by species (same 1,000-head rule as script 12) and by winter.
  C. Which half of the rule fired (snow, dry summer, or both) for hits and false payouts,
     and how many hits could have been paid EARLY: the dry-summer half is known by the
     end of September, before winter starts; the snow half only by the end of March.
  D. Cost: how often the rule pays, compared with how often disasters really happen.
  E. Independent check on 41 earlier winters (1970/71-2010/11) at AIMAG level. The rule
     was chosen on 2011/12-2017/18 soum data, so these years played no part in choosing it.
  F. Writes one outcome per soum-winter for the website map.

Outputs (outputs/): chosen_trigger_summary.csv, chosen_trigger_by_region.csv,
  chosen_trigger_by_species.csv, chosen_trigger_by_winter.csv, chosen_trigger_parts.csv,
  chosen_trigger_aimag_history.csv, chosen_trigger_soum_outcomes.csv
Association, not causation. Only built-in Python.
"""
import csv
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


engine = load("engine", "10_basis_risk.py")
species = load("species", "12_species_basis_risk.py")
num = engine.num
SNOW_CM, RAIN_PCT, LOSS = 4, 70, 6
REGIONS = engine.REGIONS


def snow_part(r):
    v = num(r["w_snow_anom_cm"]); return v is not None and v >= SNOW_CM


def rain_part(r):
    v = num(r["s_prev_summer_rain_pct_normal"]); return v is not None and v < RAIN_PCT


def rule(r):
    return snow_part(r) or rain_part(r)


def outcome(r, loss=LOSS):
    d, p = num(r["total_mortality_pct"]) >= loss, rule(r)
    return "hit" if d and p else "missed" if d else "false" if p else "correct_no_pay"


def read(path, keep):
    with open(ROOT / path, encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if keep(r)]


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def main():
    soum = read("data/processed/soum_panel_with_weather_2012_2025.csv",
                lambda r: r["in_analysis"] == "1" and r["w_snow_anom_cm"] != "" and r["total_mortality_pct"] != "")
    train = [r for r in soum if int(r["year"]) in engine.TRAIN_YEARS]
    test = [r for r in soum if int(r["year"]) in engine.TEST_YEARS]
    W = lambda path, rows: engine.write(ROOT / "outputs" / path, rows)
    print(f"RULE: snow >= +{SNOW_CM} cm vs normal OR previous summer rain < {RAIN_PCT}% of normal\n")

    # A
    summ = []
    for label, rows in [("all 2011/12-2024/25", soum), ("training 2011/12-2017/18", train), ("test 2018/19-2024/25", test)]:
        for lt in (6, 10):
            s = engine.score(rows, rule, lt)
            s["pays_in_pct_of_soum_winters"] = pct(s["payouts"], s["soum_winters"])
            s["disasters_in_pct_of_soum_winters"] = pct(s["loss_events"], s["soum_winters"])
            summ.append({"sample": label, "loss_threshold_pct": lt, **s})
    W("chosen_trigger_summary.csv", summ)
    for s in summ:
        print(f"  {s['sample']:26} loss>={s['loss_threshold_pct']:2}%: caught {s['hit_rate_pct']}% of {s['loss_events']} disasters, "
              f"false {s['false_payout_share_pct']}% of payouts, pays in {s['pays_in_pct_of_soum_winters']}% "
              f"(disasters happen in {s['disasters_in_pct_of_soum_winters']}%), deaths covered {s['deaths_covered_pct']}%")

    # B region
    reg = []
    for code, name in REGIONS.items():
        s = engine.score([r for r in soum if r["aimag_code"][:1] == code], rule, LOSS)
        reg.append({"region": name, **s})
    W("chosen_trigger_by_region.csv", reg)
    print("\nBy region:")
    for s in reg:
        print(f"  {s['region']:8} disasters {s['loss_events']:4} | caught {s['hit_rate_pct']}% | false {s['false_payout_share_pct']}% | deaths covered {s['deaths_covered_pct']}%")

    # B species
    spc = []
    for sp in species.SPECIES:
        s = engine.score(species.species_rows(soum, sp), rule, LOSS)
        spc.append({"species": sp, "min_herd": species.MIN_HERD, **s})
    W("chosen_trigger_by_species.csv", spc)
    print("\nBy species (species death rate >= 6%):")
    for s in spc:
        print(f"  {s['species']:7} disasters {s['loss_events']:4} | caught {s['hit_rate_pct']}% | false {s['false_payout_share_pct']}% | deaths covered {s['deaths_covered_pct']}%")

    # B winter
    win = []
    for y in sorted({int(r["year"]) for r in soum}):
        rows = [r for r in soum if int(r["year"]) == y]
        oc = [outcome(r) for r in rows]
        dead = sum(num(r["total_adult_losses"]) or 0 for r in rows)
        dead_paid = sum(num(r["total_adult_losses"]) or 0 for r in rows if rule(r))
        win.append({"year": y, "winter": f"{y-1}/{str(y)[2:]}", "soums": len(rows),
                    "disaster_soums": oc.count("hit") + oc.count("missed"), "paid_soums": oc.count("hit") + oc.count("false"),
                    "hits": oc.count("hit"), "missed": oc.count("missed"), "false": oc.count("false"),
                    "adult_deaths": int(dead), "deaths_in_paid_soums_pct": pct(dead_paid, dead)})
    W("chosen_trigger_by_winter.csv", win)
    print("\nBy winter:  disaster soums | paid soums | caught | missed | false | deaths in paid soums")
    for w in win:
        print(f"  {w['winter']}: {w['disaster_soums']:4} | {w['paid_soums']:4} | {w['hits']:4} | {w['missed']:4} | {w['false']:4} | {w['deaths_in_paid_soums_pct']}%")

    # C parts and timing
    parts = []
    for label, keep in [("hits", "hit"), ("false payouts", "false")]:
        rows = [r for r in soum if outcome(r) == keep]
        sn = sum(1 for r in rows if snow_part(r) and not rain_part(r))
        rn = sum(1 for r in rows if rain_part(r) and not snow_part(r))
        bo = sum(1 for r in rows if snow_part(r) and rain_part(r))
        parts.append({"group": label, "n": len(rows), "snow_only": sn, "dry_summer_only": rn, "both": bo,
                      "known_by_end_of_september_pct": pct(rn + bo, len(rows))})
    W("chosen_trigger_parts.csv", parts)
    print("\nWhich half fired:")
    for p in parts:
        print(f"  {p['group']:14} {p['n']:4}: snow only {p['snow_only']}, dry summer only {p['dry_summer_only']}, both {p['both']} "
              f"-> {p['known_by_end_of_september_pct']}% could be known by end of September")
    dis = [r for r in soum if num(r["total_mortality_pct"]) >= LOSS]
    early = sum(1 for r in dis if rain_part(r))
    print(f"  Of all {len(dis)} disasters, {early} ({pct(early, len(dis))}%) followed a dry summer, i.e. were flaggable before winter began")

    # E aimag history (unseen era)
    aim = read("data/processed/aimag_panel_with_weather_1971_2025.csv",
               lambda r: r["total_mortality_pct"] != "" and r["w_snow_anom_cm"] != "" and not r["code"].startswith("5"))  # 5 = Ulaanbaatar (NSO region code)
    hist = []
    for label, lo, hi in [("1970/71-2010/11 (never seen)", 1971, 2011), ("2011/12-2024/25", 2012, 2025)]:
        rows = [r for r in aim if lo <= int(r["year"]) <= hi]
        s = engine.score(rows, rule, LOSS)
        s["pays_in_pct_of_aimag_winters"] = pct(s["payouts"], s["soum_winters"])
        hist.append({"sample": label, **s})
    W("chosen_trigger_aimag_history.csv", hist)
    print("\nAIMAG level (same rule, same 6% line):")
    for s in hist:
        print(f"  {s['sample']:30} aimag-winters {s['soum_winters']} | disasters {s['loss_events']} | caught {s['hit_rate_pct']}% | "
              f"false {s['false_payout_share_pct']}% | pays in {s['pays_in_pct_of_aimag_winters']}% | deaths covered {s['deaths_covered_pct']}%")
    big = [r for r in aim if int(r["year"]) <= 2011 and num(r["total_mortality_pct"]) >= 15]
    print(f"  Severe aimag disasters (>= 15% died) before 2012: {len(big)}, caught {sum(rule(r) for r in big)}")

    # F map outcomes
    W("chosen_trigger_soum_outcomes.csv", [{"code": r["code"], "year": r["year"], "outcome": outcome(r)} for r in soum])


if __name__ == "__main__":
    main()
