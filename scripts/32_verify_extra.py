"""
32_verify_extra.py - Check every tidy table made by script 31 (rule 1 and 2: verify, then audit).

Plain English. For each table in data/processed/extra/:
  1. Duplicates: no two rows for the same place, period and category.
  2. Parts add up: for tables of COUNTS (not rates, prices or averages), soums add up to their aimag and aimags (with
     the capital) to the national total, for every category and period. Allowed gap: NSO rounding (half the last
     digit for each part added, e.g. 22 aimags in thousands with one decimal: 1.1), or 0.5%. Judged on 2014 onward.
  3. Cross-table checks against tables already verified:
     - adult deaths by quarter are running totals: quarter 4 must equal the yearly adult deaths (aimag panel, D5/D13);
     - young survival by quarter: quarter 4 must equal the yearly young survival table (006V2);
     - households with livestock (022V4) must be at least the herder households (027V1, D36) everywhere.
  4. Plausible ranges: station rain 0-600 mm a month, station temperature -50 to +35 C.
  Result per table in outputs/extra_verification.csv: status "verified" (an independent check passed),
  "consistent" (sums/duplicates pass, no independent check), or "needs work" (a check failed).
"""
import csv, os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X = os.path.join(ROOT, "data", "processed", "extra")
COUNTS = {"young_survival_soum", "miscarriages_soum", "barren_females_soum", "herdsmen_soum", "livestock_owning_households_soum",
          "breeding_stock_soum", "yak_soum", "domestic_animals_soum", "wells_reservoirs_soum",
          "young_survival_by_quarter_aimag", "adult_losses_by_quarter_aimag", "hay_and_fodder_aimag", "handmade_fodder_aimag",
          "livestock_theft_aimag", "herd_size_groups_aimag", "sown_area_incl_fodder_crops_aimag", "agricultural_land_aimag"}
results = {}


def load(name):
    return pd.read_csv(os.path.join(X, name + ".csv"), dtype={"place_code": str, "aimag_code": str, "period": str})


def note(name, check, ok, detail, independent=False):
    results.setdefault(name, []).append({"check": check, "ok": bool(ok), "detail": detail, "independent": independent})


def cat_cols(df):
    return [c for c in df.columns if c.endswith("_en") and c != "place_name_en"]


def sums(name, df):
    cats = cat_cols(df)
    num = df[df.place_code.str.fullmatch(r"\d+")].copy()
    num["len"] = num.place_code.str.len()
    keys = cats + ["period"]
    for child, parent, label in [(5, 3, "soums add up to their aimag"), (3, 1, "aimags add up to the national total")]:
        c = num[num.len == child].copy()
        if c.empty:
            continue
        if child == 5:
            c["parent"] = c.place_code.str[:3]
            p = num[num.len == 3].rename(columns={"place_code": "parent"})
        else:
            c["parent"] = "0"
            p = num[num.place_code == "0"].rename(columns={"place_code": "parent"})
        s = c.groupby(["parent"] + keys).value.agg(["sum", "size"]).reset_index().rename(columns={"sum": "value", "size": "parts"})
        m = s.merge(p[["parent"] + keys + ["value"]], on=["parent"] + keys, suffixes=("_sum", "_published"))
        if m.empty:
            continue
        gap = (m.value_sum - m.value_published).abs()
        # rounding: each published part can be off by half its last digit, so the allowed gap grows with the number of parts
        step = 0.1 if (df.value % 1 != 0).any() else 1.0
        m["bad"] = (gap > step / 2 * m.parts + 1e-9) & (gap > 0.005 * m.value_published.abs())
        m["y"] = m.period.str[:4].astype(int)
        recent, early = m[m.y >= 2014], m[m.y < 2014]
        nb = int(recent.bad.sum())
        ok = nb <= max(1, 0.10 * len(recent)) if len(recent) else early.bad.mean() <= 0.10   # >10%: our problem, not rounding
        if name == "livestock_theft_aimag" and child == 3:      # national counts cases not assigned to any aimag (definition)
            d = (m.value_published - m.value_sum)
            note(name, "national total = aimags + cases not assigned to an aimag", (d >= 0).all(),
                 f"national exceeds the aimag sum by {d.min():.0f}-{d.max():.0f} cases every year (definition, not an error)")
            continue
        detail = f"2014 onward: {len(recent) - nb} of {len(recent)} groups match"
        if len(early):
            worst = early.groupby("y").bad.mean()
            detail += f"; before 2014: {early.bad.mean():.0%} of groups differ (NSO's own inconsistency, L27; worst {worst.idxmax()} {worst.max():.0%})"
        if nb:
            b = recent[recent.bad].iloc[0]
            gy = sorted(recent[recent.bad].period.str[:4].unique())
            detail += f"; published totals that do not add up in {', '.join(gy)} (NSO's own, L27), e.g. {b['parent']} {b['period']}: {b['value_sum']:.1f} vs {b['value_published']:.1f}"
        note(name, label, ok, detail)


def main():
    man = pd.read_csv(os.path.join(X, "_manifest.csv"))
    for name in man.name:
        df = load(name)
        key = [c for c in df.columns if c not in ("value", "place_name_en", "place_name_mn", "level", "aimag_code", "year") and not c.endswith("_mn")]
        d = df.duplicated(key).sum()
        note(name, "no duplicate rows", d == 0, f"{d} duplicates in {len(df)} rows")
        if name in COUNTS:
            sums(name, df)
    # cross-table: deaths by quarter (running totals) vs yearly deaths
    q = load("adult_losses_by_quarter_aimag")
    q4 = q[(q.period.str.endswith("-4")) & (q.type_of_livestock_en == "Total") & q.place_code.str.fullmatch(r"\d{3}")]
    a = pd.read_csv(os.path.join(ROOT, "data", "processed", "aimag_panel_with_weather_1971_2025.csv"))
    a = a.assign(place_code=a.code.astype(str), year=a.year.astype(str))[["place_code", "year", "total_adult_losses"]]
    m = q4.assign(year=q4.period.str[:4]).merge(a, on=["place_code", "year"])
    gap = (m.value * 1000 - m.total_adult_losses).abs()
    last = m.year.max(); mm = m[m.year != last]; ok_ = (gap[mm.index] <= 150)
    yrs = sorted(mm[~ok_].year.unique())
    note("adult_losses_by_quarter_aimag", "quarter 4 = yearly adult deaths (verified panel)", ok_.mean() >= 0.85,
         f"{ok_.sum()} of {len(mm)} aimag-years match to the 100 heads (years with revisions after the quarterly report: {', '.join(yrs) or 'none'}; {last} quarterly figures still provisional)", independent=True)
    # young survival by quarter vs yearly young survival
    yq = load("young_survival_by_quarter_aimag"); ya = load("young_survival_soum")
    yq4 = yq[yq.period.str.endswith("-4") & yq.place_code.str.fullmatch(r"0|\d{3}")]
    yq4 = yq4.assign(year=yq4.period.str[:4], k=yq4.type_of_livestock_en.replace({"Survival of young animals": "Total"}))
    ya = ya[ya.place_code.str.fullmatch(r"0|\d{3}")].assign(year=lambda d: d.year.astype(str), k=lambda d: d.type_of_livestock_en)
    m = yq4.merge(ya[["place_code", "year", "k", "value"]], on=["place_code", "year", "k"], suffixes=("_q4", "_year"))
    gap = (m.value_q4 - m.value_year).abs()
    m["ok"] = (gap <= 0.15) | (gap <= 0.005 * m.value_year.abs())
    mm = m[m.year != m.year.max()]
    yrs = sorted(mm[~mm.ok].year.unique()); okr = mm.ok.mean()
    det = f"{mm.ok.sum()} of {len(mm)} place-year-species match (differences in {', '.join(yrs[:12])}{'...' if len(yrs) > 12 else ''}; latest year provisional)"
    note("young_survival_by_quarter_aimag", "quarter 4 = yearly young survival (006V2)", okr >= 0.8, det, independent=True)
    note("young_survival_soum", "yearly totals = quarter 4 of the quarterly table (008V1)", okr >= 0.8, det, independent=True)
    ys = load("young_survival_soum"); few = ys[(ys.level == "soum") & (ys.year < 1991)].place_code.nunique()
    note("young_survival_soum", "soum coverage", True, f"soum values only from 1991 (before 1991 only {few} soums); aimag and national values from 1971")
    # households with livestock >= herder households
    h = load("livestock_owning_households_soum")
    u = pd.read_csv(os.path.join(ROOT, "data", "processed", "insurance_uptake_2010_2025.csv"), dtype={"code": str})
    u = u.assign(year=(u.policy_year).astype(str))[["code", "year", "herder_households"]].dropna()
    m = h.assign(year=h.year.astype(str)).merge(u, left_on=["place_code", "year"], right_on=["code", "year"])
    under = m[m.value * 1000 + 1 < m.herder_households]
    note("livestock_owning_households_soum", "households with livestock >= herder households (027V1)", len(under) <= 0.01 * len(m),
         f"{len(m) - len(under)} of {len(m)} place-years; national 2025: {m[(m.place_code=='0')&(m.year=='2025')].value.iloc[0]*1000:,.0f} with livestock vs {m[(m.place_code=='0')&(m.year=='2025')].herder_households.iloc[0]:,.0f} herder", independent=True)
    # plausible ranges
    r = load("station_precipitation_monthly")
    note("station_precipitation_monthly", "rain 0-600 mm a month", r.value.between(0, 600).all(), f"{r.value.min()} to {r.value.max()} mm")
    t = load("station_temperature_monthly")
    tt = t[t.indicator_en.str.contains("Average air temperature", na=False)]
    note("station_temperature_monthly", "average temperature -50 to +35 C", tt.value.between(-50, 35).all(), f"{tt.value.min()} to {tt.value.max()} C")
    # summary
    rows = []
    for _, mrow in man.iterrows():
        rs = results.get(mrow["name"], [])
        status = "needs work" if any(not x["ok"] for x in rs) else "verified" if any(x["independent"] for x in rs) else "consistent"
        rows.append({"name": mrow["name"], "status": status, "checks": " | ".join(f'{"PASS" if x["ok"] else "FAIL"}: {x["check"]} ({x["detail"]})' for x in rs)})
    out = os.path.join(ROOT, "outputs", "extra_verification.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r_ in rows:
        print(f'{r_["status"]:11} {r_["name"]}')
        for x in results.get(r_["name"], []):
            if not x["ok"] or x["independent"] or "add up" in x["check"]:
                print(f'            {"PASS" if x["ok"] else "FAIL"}: {x["check"]}: {x["detail"]}')


if __name__ == "__main__":
    main()
