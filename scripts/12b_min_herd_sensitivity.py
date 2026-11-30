"""
12b_min_herd_sensitivity.py  -  does the 1,000-head rule (D22) change the species results?

Reruns the species numbers with MIN_HERD = 500, 1,000 and 2,000 head: how many
soum-winters are kept, how many species disasters (6%+), how many are hidden by the
all-animal total, and how much the chosen trigger (D25) catches.
Output: outputs/species_min_herd_sensitivity.csv. Only built-in Python.
"""
import csv
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(n, f):
    s = importlib.util.spec_from_file_location(n, ROOT / "scripts" / f)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


species = load("species", "12_species_basis_risk.py")
chosen = load("chosen", "14_chosen_trigger.py")
num = species.num


def main():
    with open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8") as fh:
        panel = [r for r in csv.DictReader(fh) if r["in_analysis"] == "1" and r["w_snow_anom_cm"] != ""]
    out = []
    for mh in (500, 1000, 2000):
        species.MIN_HERD = mh
        for sp in species.SPECIES:
            rows = species.species_rows(panel, sp)
            ev = [r for r in rows if num(r["total_mortality_pct"]) >= 6]
            hid = sum(1 for r in ev if num(r["all_species_mortality_pct"]) < 6)
            s = chosen.engine.score(rows, chosen.rule, 6)
            out.append({"min_herd": mh, "species": sp, "soum_winters": len(rows), "disasters": len(ev),
                        "hidden_by_total": hid, "hidden_pct": round(100 * hid / len(ev), 1) if ev else None,
                        "trigger_caught_pct": s["hit_rate_pct"], "trigger_false_pct": s["false_payout_share_pct"]})
    with open(ROOT / "outputs/species_min_herd_sensitivity.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    for r in out:
        print(f"min {r['min_herd']:5} {r['species']:7} kept {r['soum_winters']:4} | disasters {r['disasters']:4} | hidden {r['hidden_pct']}% | trigger caught {r['trigger_caught_pct']}%")
    print("saved outputs/species_min_herd_sensitivity.csv")


if __name__ == "__main__":
    main()
