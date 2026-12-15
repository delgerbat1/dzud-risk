"""
29_extra_tables_summary.py - What is actually inside each table downloaded by script 28?

Plain English: opens every raw file in data/raw/nso_extra/, counts places (and how many are soums), periods, values,
and how many values are blank (NSO's ".."). Nothing is changed. One row per table in outputs/nso_extra_summary.csv.
"""
import csv, glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for folder in sorted(glob.glob(os.path.join(ROOT, "data", "raw", "nso_extra", "DT_*"))):
    done = [f for f in os.listdir(folder) if f.startswith("COMPLETE_")]
    name, title = (open(os.path.join(folder, done[0]), encoding="utf-8").read().splitlines() + ["", ""])[:2] if done else ("", "")
    places, periods, n, blank = set(), set(), 0, 0
    for p in sorted(glob.glob(os.path.join(folder, "part*.json"))):
        d = json.load(open(p, encoding="utf-8-sig"))
        for dim_id in d["id"]:
            cats = d["dimension"][dim_id]["category"]["index"]
            lab = d["dimension"][dim_id]["label"].lower()
            if dim_id == d["id"][-1] or any(w in lab for w in ("year", "month", "quarter", "он", "сар", "улирал")):
                periods.update(cats)
            elif any(c.isdigit() and len(c) <= 5 for c in cats) and len(cats) > 5:
                places.update(cats)
        vals = d["value"] if isinstance(d["value"], list) else list(d["value"].values())
        n += len(vals); blank += sum(v is None for v in vals)
    per = sorted(periods)
    rows.append({"table": os.path.basename(folder), "name": name, "title": title[:120],
                 "places": len(places), "soums": sum(1 for c in places if c.isdigit() and len(c) == 5),
                 "first_period": per[0] if per else "", "last_period": per[-1] if per else "", "n_periods": len(per),
                 "values": n, "blank_pct": round(100 * blank / n, 1) if n else ""})
out = os.path.join(ROOT, "outputs", "nso_extra_summary.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f'{r["name"][:40]:40} places {r["places"]:>4} (soums {r["soums"]:>3})  {r["first_period"]:>8}..{r["last_period"]:<8} '
          f'({r["n_periods"]:>3})  values {r["values"]:>7}  blank {r["blank_pct"]}%')
