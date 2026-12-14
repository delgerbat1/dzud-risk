"""
22_uptake_patterns.py - Which soums insure more? Does insurance rise or fall after a bad winter?

Plain English:
  Uses the official NSO insurance table (built by script 20) and our soum panel. Two questions, ASSOCIATION ONLY:
  A. Across soums: is the average share of herder households insured (policy years 2012-2023) higher where
     (1) herds per household are bigger, (2) the soum usually loses more animals, (3) goats are a larger share
     of the herd? Measured with Spearman rank correlation (rho: -1 to +1, 0 = no link).
  B. Over time, inside each soum: after a winter with high deaths (and so, under the law, a payout if deaths
     passed 6%), does the number of insured households for the next policy year go up or down? Grouped by how
     hard the winter was, all winters 2011/12-2023/24. Compared with the national change that year, so a
     country-wide trend does not look like a local reaction.
  Rows where insured households exceed herder households (uptake > 100%) are dropped (L21).

Inputs : data/processed/insurance_uptake_2010_2025.csv, data/processed/soum_panel_with_weather_2012_2025.csv
Outputs: outputs/uptake_by_soum.csv, outputs/uptake_by_herd_quarter.csv, outputs/uptake_after_bad_winters.csv
"""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
u = pd.read_csv(os.path.join(ROOT, "data", "processed", "insurance_uptake_2010_2025.csv"))
p = pd.read_csv(os.path.join(ROOT, "data", "processed", "soum_panel_with_weather_2012_2025.csv"))
u = u[u.level == "soum"].copy()
n_over = int((u.uptake_pct > 100).sum())
u.loc[u.uptake_pct > 100, ["uptake_pct", "insured_households"]] = None
p = p[(p.is_ulaanbaatar == 0) & (p.in_analysis == 1)]

# ---- A. cross-section ----
SU = {"horse": 7, "cattle": 6, "camel": 5, "sheep": 1, "goat": 0.9}
p = p.assign(su=sum(p[f"{k}_head_start"].fillna(0) * f for k, f in SU.items()),
             goat_share=p.goat_head_start / p.total_head_start)
# panel year Y has head_start = count at end of Y-1, the herd that policy year Y-1 insured
hh = u[["code", "policy_year", "herder_households", "uptake_pct"]].rename(columns={"policy_year": "py"})
p["py"] = p.year - 1
m = p.merge(hh, on=["code", "py"], how="left")
m["su_per_hh"] = m.su / m.herder_households
keep = m[m.py.between(2012, 2023)]
soum = keep.groupby("code").agg(name_en=("name_en", "first"), aimag=("aimag_name_en", "first"),
                                mean_uptake_pct=("uptake_pct", "mean"), su_per_household=("su_per_hh", "median"),
                                median_mortality_pct=("total_mortality_pct", "median"),
                                goat_share=("goat_share", "median"), n_years=("uptake_pct", "count"))
soum = soum[soum.n_years >= 8]
soum.round(3).to_csv(os.path.join(ROOT, "outputs", "uptake_by_soum.csv"))
print(f"Dropped {n_over} soum-years with uptake > 100%.")
print(f"\nA. Across {len(soum)} soums (mean uptake 2012-2023; median {soum.mean_uptake_pct.median():.1f}%):")
for c, lab in [("su_per_household", "herd size per household (sheep units)"),
               ("median_mortality_pct", "usual death rate"), ("goat_share", "goat share of herd")]:
    x = soum[["mean_uptake_pct", c]].dropna()      # Spearman = Pearson on ranks (scipy not needed)
    print(f"  uptake vs {lab:40}: rho = {x.mean_uptake_pct.rank().corr(x[c].rank()):+.2f} (n={len(x)})")
q = pd.qcut(soum.su_per_household, 4, labels=["smallest", "2nd", "3rd", "largest"])
qt = soum.groupby(q, observed=True).agg(soums=("mean_uptake_pct", "size"), median_uptake_pct=("mean_uptake_pct", "median"),
                                        median_su_per_household=("su_per_household", "median")).round(1)
qt.to_csv(os.path.join(ROOT, "outputs", "uptake_by_herd_quarter.csv"))
print("  median uptake by herd-size quarter:", qt.median_uptake_pct.to_dict())

# ---- B. reaction after a winter ----
ins = u.set_index(["code", "policy_year"]).insured_households
share = u.set_index(["code", "policy_year"]).uptake_pct
herders = u.set_index(["code", "policy_year"]).herder_households
nat = u.groupby("policy_year").insured_households.sum()
rows = []
for _, r in p.iterrows():
    Y = r.year                       # winter (Y-1)/Y; policies bought in Y-1 covered it; next purchase is policy year Y
    a, b = ins.get((r.code, Y - 1)), ins.get((r.code, Y))
    if pd.isna(a) or pd.isna(b) or a < 10 or pd.isna(r.total_mortality_pct) or Y > 2024:
        continue
    rows.append({"code": r.code, "winter": r.winter, "mortality_pct": r.total_mortality_pct,
                 "change_pct": 100 * (b - a) / a, "national_change_pct": 100 * (nat[Y] - nat[Y - 1]) / nat[Y - 1],
                 # check: did insured households fall only because families stopped herding?
                 "herder_hh_change_pct": 100 * (herders.get((r.code, Y)) - herders.get((r.code, Y - 1))) / herders.get((r.code, Y - 1)),
                 "uptake_change_pts": share.get((r.code, Y)) - share.get((r.code, Y - 1))})
d = pd.DataFrame(rows)
d["relative_change_pct"] = d.change_pct - d.national_change_pct
d["group"] = pd.cut(d.mortality_pct, [-1, 6, 15, 30, 101], labels=["under 6%", "6-15%", "15-30%", "30%+"])
g = d.groupby("group", observed=True).agg(soum_winters=("code", "size"), median_change_pct=("change_pct", "median"),
                                         median_vs_national_pct=("relative_change_pct", "median"),
                                         median_herder_hh_change_pct=("herder_hh_change_pct", "median"),
                                         median_uptake_change_pts=("uptake_change_pts", "median"))
g.round(1).to_csv(os.path.join(ROOT, "outputs", "uptake_after_bad_winters.csv"))
print("\nB. Change in insured households the next policy year, by how hard the winter was (all winters 2011/12-2023/24):")
print(g.round(1).to_string())
for lab, dd in [("without 2023/24", d[d.winter != "2023/24"]), ("only 2023/24", d[d.winter == "2023/24"])]:
    gg = dd.groupby("group", observed=True).relative_change_pct.agg(["median", "size"]).round(1)
    print(f"  vs national, {lab}: " + ", ".join(f"{k} {v['median']:+.1f}% (n={int(v['size'])})" for k, v in gg.iterrows()))
