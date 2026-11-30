"""
15b_fixed_early_rules.py  -  early triggers FIXED IN ADVANCE from theory (D27)

Why: script 15 let the computer choose among hundreds of rules on only 7 training
winters (2 of which hold 68% of the disasters). It picked rules that fit those winters
and failed later (over-fitting). Here the rules are written down first, from the UN
definition and the herders' saying "зуд зунаас", with the same cut-offs as D25, and
nothing is tuned. Each is judged on every period.
  A  by 1 Oct : summer rain < 70% of normal
  B  by 1 Jan : A OR Oct-Dec snow >= +4 cm vs normal
  C  by 1 Apr : A OR Nov-Mar snow >= +4 cm vs normal   (= D25 rule)
Output: outputs/early_trigger_fixed_rules.csv
"""
import csv
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("e", ROOT / "scripts/15_early_trigger.py")
e = importlib.util.module_from_spec(spec); spec.loader.exec_module(e)
ge = lambda r, k, c: r[k] is not None and r[k] >= c
dry = lambda r: r["rain_JJA_pct"] is not None and r["rain_JJA_pct"] < 70
RULES = {"A by 1 Oct: dry summer": dry,
         "B by 1 Jan: dry summer OR Oct-Dec snow >= +4 cm": lambda r: dry(r) or ge(r, "snow_OND_anom", 4),
         "C by 1 Apr: dry summer OR Nov-Mar snow >= +4 cm (D25)": lambda r: dry(r) or ge(r, "snow_NM_anom", 4)}


def main():
    w = e.load_weather()
    soum = e.build_rows("soum", "data/processed/soum_panel_with_weather_2012_2025.csv", w,
                        lambda r: r["in_analysis"] == "1" and r["total_mortality_pct"] != "")
    aim = e.build_rows("aimag", "data/processed/aimag_panel_with_weather_1971_2025.csv", w,
                       lambda r: r["total_mortality_pct"] != "" and not r["code"].startswith("5"))  # 5 = Ulaanbaatar (NSO region code)
    periods = {"soum 2011/12-2024/25": soum,
               "soum without 2023/24": [r for r in soum if r["year"] != 2024],
               "aimag 1970/71-2010/11": [r for r in aim if r["year"] <= 2011],
               "aimag 1990/91-2010/11": [r for r in aim if 1991 <= r["year"] <= 2011]}
    out = []
    for name, fn in RULES.items():
        print(name)
        for p, rows in periods.items():
            s = e.stats(rows, fn)
            out.append({"rule": name, "period": p, **s})
            print(f"  {p:24} caught {s['caught_pct']}% of {s['disasters']} | false {s['false_share_pct']}% | pays in {s['pays_in_pct']}% | deaths covered {s['deaths_covered_pct']}%")
        print()
    with open(ROOT / "outputs/early_trigger_fixed_rules.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(out[0])); wr.writeheader(); wr.writerows(out)
    print("saved outputs/early_trigger_fixed_rules.csv")


if __name__ == "__main__":
    main()
