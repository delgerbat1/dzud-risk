"""
12_species_basis_risk.py  -  Part B by species: horses, cattle, camels, sheep, goats

Why: Mongolia's existing index insurance pays per SPECIES (a soum's death rate for,
say, cattle above a threshold), not on all animals together. A dzud can kill many
cattle and horses while sheep and goats survive, so a "total" view can hide losses.

What it does (soum-winters 2012-2025 with in_analysis = 1):
  1. For each species, a LOSS EVENT = that species' death rate in the soum >= 6%
     (and 10%), counted only where the soum had at least MIN_HERD of that species at
     the start of the year (tiny herds give jumpy rates: 1 dead camel out of 20 = 5%).
  2. Scores the same EXAMPLE weather triggers as 10_basis_risk.py, per species:
     hit rate, missed payouts, false-payout share, deaths covered.
  3. Spearman correlation between each species' death rate and each weather measure.
  4. "Hidden losses": soum-winters where a species lost >= 6% but the total death rate
     stayed under 6%, i.e. losses a total-only trigger design would never even see.

Outputs:
  outputs/species_basis_risk.csv      species x trigger x loss threshold
  outputs/species_correlations.csv    species x weather measure
  outputs/species_hidden_losses.csv   species: events hidden by the total
Triggers are still PLACEHOLDERS (D20). MIN_HERD is a choice to defend (DECISIONS D22).
Association, not causation. Only built-in Python.
"""
import csv
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPECIES = ["horse", "cattle", "camel", "sheep", "goat"]
LOSS_THRESHOLDS = [6, 10]
MIN_HERD = 1000
WEATHER = ["w_temp_anom_c", "w_coldest_month_temp_c", "w_snow_anom_cm", "w_max_month_snow_cm",
           "s_prev_summer_rain_pct_normal", "a_soil_moist_pct_normal", "sp_temp_anom_c"]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


engine = load("engine", "10_basis_risk.py")      # triggers + scoring, so both scripts agree
look = load("look", "09_first_look.py")          # spearman()
num = engine.num


def species_rows(panel, sp):
    """Rows where this species has a usable death rate and a big enough herd."""
    out = []
    for r in panel:
        start, pct = num(r[f"{sp}_head_start"]), num(r[f"{sp}_mortality_pct"])
        if start is not None and start >= MIN_HERD and pct is not None:
            # engine.score() reads total_* columns, so give it this species' numbers instead
            out.append({**r, "all_species_mortality_pct": r["total_mortality_pct"],
                        "total_mortality_pct": r[f"{sp}_mortality_pct"],
                        "total_adult_losses": r[f"{sp}_adult_losses"]})
    return out


def main():
    with open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8") as fh:
        panel = [r for r in csv.DictReader(fh)
                 if r["in_analysis"] == "1" and r["w_snow_anom_cm"] != ""]
    print(f"{len(panel)} soum-winters in the analysis; species counted where the soum had "
          f">= {MIN_HERD:,} head at the start of the year\n")

    scores, corrs, hidden = [], [], []
    for sp in SPECIES:
        rows = species_rows(panel, sp)
        print(f"{sp.upper()}: {len(rows)} soum-winters ({len(panel) - len(rows)} left out: herd too small or no data)")
        for lt in LOSS_THRESHOLDS:
            for name, trig in engine.EXAMPLES.items():
                s = engine.score(rows, trig, lt)
                scores.append({"species": sp, "trigger": name, "loss_threshold_pct": lt, "min_herd": MIN_HERD, **s})
                if lt == 6 and "OR" in name:
                    print(f"  loss >= 6%: {s['loss_events']} events | snow-OR-cold trigger: hit rate "
                          f"{s['hit_rate_pct']}%, missed {s['missed_payouts']}, "
                          f"false payouts {s['false_payout_share_pct']}%, deaths covered {s['deaths_covered_pct']}%")
        for w in WEATHER:
            pairs = [(num(r[w]), num(r["total_mortality_pct"])) for r in rows]
            pairs = [p for p in pairs if p[0] is not None]
            rho = look.spearman([a for a, _ in pairs], [b for _, b in pairs])
            corrs.append({"species": sp, "weather_measure": w, "spearman_rho": round(rho, 3), "n": len(pairs)})
        n_hid = sum(1 for r in rows if num(r["total_mortality_pct"]) >= 6
                    and num(r["all_species_mortality_pct"]) < 6)
        n_ev = sum(1 for r in rows if num(r["total_mortality_pct"]) >= 6)
        hidden.append({"species": sp, "species_loss_events_6pct": n_ev, "hidden_by_total_under_6pct": n_hid,
                       "hidden_share_pct": round(100 * n_hid / n_ev, 1) if n_ev else None})
        print(f"  hidden: {n_hid} of {n_ev} species loss events happened while the TOTAL death rate was under 6%\n")

    for name, rows in [("species_basis_risk", scores), ("species_correlations", corrs), ("species_hidden_losses", hidden)]:
        engine.write(ROOT / f"outputs/{name}.csv", rows)

    print("\nStrongest weather link per species (Spearman rho, death rate vs measure):")
    for sp in SPECIES:
        c = sorted((x for x in corrs if x["species"] == sp), key=lambda x: -abs(x["spearman_rho"]))[:3]
        print(f"  {sp:7} " + " | ".join(f"{x['weather_measure']} {x['spearman_rho']:+.2f}" for x in c))


if __name__ == "__main__":
    main()
