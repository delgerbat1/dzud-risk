"""
30_station_rain_check.py - Was summer 2023 dry? Ask the weather stations (ground truth), not only models (D49, D51).

Plain English:
  NSO table DT_NSO_2400_026V1 gives monthly rainfall measured at 29 weather stations (2005-2026). For each station:
  June-August rain in 2023 as % of that station's own 2005-2022 average (years with all three months only; at least
  12 such years). Then the same measure, same years, for the two model sources in the station's aimag:
    ERA5-Land  (our weather source; median of the aimag's soums, data/processed/weather_monthly_1970_2025.csv)
    NASA POWER (median of the aimag's soums, data/raw/power/power_prectotcorr_monthly_all_soums.json)
  Station -> aimag assignment is by geography (D56): towns that are not aimag centres are placed in their aimag,
  e.g. "Sukhbaatar" is the town in Selenge, not Sukhbaatar aimag (whose centre is Baruun-Urt).
  The second Ulaanbaatar row in the NSO table (label with leading spaces) is a second city station; kept separately.
  Part 2: the same comparison for EVERY summer 2005-2025 (each summer as % of 2005-2022 average, excluding that
  summer from its own baseline), to see whether 2023 is a one-off error or ERA5-Land summer rain is off generally.
Output: outputs/station_rain_check_2023.csv, outputs/station_rain_check_by_summer.csv
"""
import csv, glob, json, os
from statistics import median

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AIMAG = {"Ulgii": 183, "Altai": 182, "Uliastai": 181, "Tosontsengel": 181, "Ulaangom": 185, "Khovd": 184,
         "Tsetserleg": 265, "Bayankhongor": 264, "Bulgan": 263, "Erdenet": 261, "Arvaikheer": 262, "Kharkhorin": 262,
         "Murun": 267, "Khatgal": 267, "Choir": 342, "Darkhan": 345, "Sainshand": 344, "Zamiin-Uud": 344,
         "Mandalgovi": 348, "Dalanzadgad": 346, "Khanbogd": 346, "Sukhbaatar": 343, "Baruunkharaa": 343,
         "Zuunkharaa": 343, "Zuunmod": 341, "Choibalsan": 421, "Baruun-Urt": 422, "Undurkhaan": 423,
         "Ulaanbaatar": 511, "Ulaanbaatar (2)": 511}
BASE = range(2005, 2023)


def pct2023(series):
    """series: {(year, month): mm}. JJA 2023 as % of mean JJA over 2005-2022 (complete summers only)."""
    jja = {y: sum(series[(y, m)] for m in (6, 7, 8)) for y in list(BASE) + [2023]
           if all(series.get((y, m)) is not None for m in (6, 7, 8))}
    base = [jja[y] for y in BASE if y in jja]
    if 2023 not in jja or len(base) < 12:
        return None, len(base)
    return 100 * jja[2023] / (sum(base) / len(base)), len(base)


# stations
st = {}
for p in sorted(glob.glob(os.path.join(ROOT, "data", "raw", "nso_extra", "DT_NSO_2400_026V1", "part*.json"))):
    d = json.load(open(p, encoding="utf-8-sig"))
    sdim, tdim = d["id"][0], d["id"][-1]
    s_lab = d["dimension"][sdim]["category"]["label"]; s_idx = d["dimension"][sdim]["category"]["index"]
    t_lab = d["dimension"][tdim]["category"]["label"]; t_idx = d["dimension"][tdim]["category"]["index"]
    nt = len(t_idx)
    for sc, si in s_idx.items():
        name = s_lab[sc].strip() + (" (2)" if s_lab[sc].startswith(" ") else "")
        for tc, ti in t_idx.items():
            v = d["value"][si * nt + ti]
            y, m = t_lab[tc].split("-")
            st.setdefault(name, {})[(int(y), int(m))] = v

# models, by aimag (median of soums)
soums_by_aimag = {}
for r in csv.DictReader(open(os.path.join(ROOT, "data", "processed", "places.csv"), encoding="utf-8")):
    if r["level"] == "soum" and r["aimag_code"]:
        soums_by_aimag.setdefault(int(r["aimag_code"]), set()).add(r["code"])
era = {}
for r in csv.DictReader(open(os.path.join(ROOT, "data", "processed", "weather_monthly_1970_2025.csv"), encoding="utf-8")):
    if r["level"] == "soum" and r["precip_mm"] not in ("", None):
        y, m = int(r["month"][:4]), int(r["month"][5:7])
        if m in (6, 7, 8) and 2005 <= y <= 2023:
            era.setdefault(r["code"], {})[(y, m)] = float(r["precip_mm"])
pw_raw = json.load(open(os.path.join(ROOT, "data", "raw", "power", "power_prectotcorr_monthly_all_soums.json")))
DAYS = {6: 30, 7: 31, 8: 31}
pw = {c: {(int(k[:4]), int(k[4:])): v * DAYS[int(k[4:])] for k, v in d.items() if int(k[4:]) in DAYS and v is not None and v >= 0}
      for c, d in pw_raw.items() if not c.startswith("_") and d}


def model_pct(src, aimag):
    vals = [pct2023(src[c])[0] for c in soums_by_aimag.get(aimag, ()) if c in src]
    vals = [v for v in vals if v is not None]
    return (round(median(vals), 1), len(vals)) if vals else (None, 0)


rows = []
for name, series in st.items():
    p, n = pct2023(series)
    a = AIMAG[name]
    e, ne = model_pct(era, a); w, nw = model_pct(pw, a)
    rows.append({"station": name, "aimag_code": a, "station_2023_pct": round(p, 1) if p else "", "station_base_years": n,
                 "era5land_aimag_2023_pct": e if e is not None else "", "power_aimag_2023_pct": w if w is not None else "",
                 "soums_era5": ne, "soums_power": nw})
out = os.path.join(ROOT, "outputs", "station_rain_check_2023.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
print(f"{'station':16} {'aimag':>5} {'STATION':>8} {'ERA5-L':>7} {'POWER':>6}   (summer 2023, % of 2005-2022 average)")
for r in rows:
    print(f'{r["station"]:16} {r["aimag_code"]:>5} {str(r["station_2023_pct"]):>8} {str(r["era5land_aimag_2023_pct"]):>7} {str(r["power_aimag_2023_pct"]):>6}')
ok = [r for r in rows if r["station_2023_pct"] != ""]
s = [r["station_2023_pct"] for r in ok]; e = [r["era5land_aimag_2023_pct"] for r in ok if r["era5land_aimag_2023_pct"] != ""]
p = [r["power_aimag_2023_pct"] for r in ok if r["power_aimag_2023_pct"] != ""]
print(f"\nStations with a usable record: {len(ok)}")
print(f"Median: stations {median(s):.0f}% | ERA5-Land {median(e):.0f}% | NASA POWER {median(p):.0f}%")
print(f"Under 70% of normal: stations {sum(v < 70 for v in s)} of {len(s)} | ERA5-Land {sum(v < 70 for v in e)} of {len(e)} | POWER {sum(v < 70 for v in p)} of {len(p)}")
mad = lambda xs, ys: median(abs(x - y) for x, y in zip(xs, ys))
pairs = [(r["station_2023_pct"], r["era5land_aimag_2023_pct"], r["power_aimag_2023_pct"]) for r in ok
         if r["era5land_aimag_2023_pct"] != "" and r["power_aimag_2023_pct"] != ""]
print(f"Typical gap from the station: ERA5-Land {mad([a for a,_,_ in pairs],[b for _,b,_ in pairs]):.0f} points | "
      f"NASA POWER {mad([a for a,_,_ in pairs],[c for _,_,c in pairs]):.0f} points")


# ---- part 2: every summer ----
def pct_year(series, Y):
    jja = {y: sum(series[(y, m)] for m in (6, 7, 8)) for y in range(2005, 2026)
           if all(series.get((y, m)) is not None for m in (6, 7, 8))}
    base = [jja[y] for y in BASE if y in jja and y != Y]
    if Y not in jja or len(base) < 12:
        return None
    return 100 * jja[Y] / (sum(base) / len(base))


era_all = {}
for r in csv.DictReader(open(os.path.join(ROOT, "data", "processed", "weather_monthly_1970_2025.csv"), encoding="utf-8")):
    if r["level"] == "soum" and r["precip_mm"] not in ("", None):
        y, m = int(r["month"][:4]), int(r["month"][5:7])
        if m in (6, 7, 8) and 2005 <= y <= 2025:
            era_all.setdefault(r["code"], {})[(y, m)] = float(r["precip_mm"])


def model_year(src, aimag, Y):
    v = [pct_year(src[c], Y) for c in soums_by_aimag.get(aimag, ()) if c in src]
    v = [x for x in v if x is not None]
    return median(v) if v else None


def rank_corr(a, b):
    ra = {i: r for r, i in enumerate(sorted(range(len(a)), key=lambda i: a[i]))}
    rb = {i: r for r, i in enumerate(sorted(range(len(b)), key=lambda i: b[i]))}
    n = len(a); ma = (n - 1) / 2
    num = sum((ra[i] - ma) * (rb[i] - ma) for i in range(n)); den = sum((ra[i] - ma) ** 2 for i in range(n))
    return num / den if den else None


yrs = []
print(f"\n{'summer':6} {'stations':>8} {'ERA5-L':>7} {'POWER':>6} {'gapE':>5} {'gapP':>5} {'rankE':>6} {'rankP':>6}  (median % of normal; typical gap; agreement on which places were drier)")
for Y in range(2005, 2026):
    trip = []
    for name, series in st.items():
        a = AIMAG[name]; sv = pct_year(series, Y)
        ev = model_year(era_all, a, Y); pv = model_year(pw, a, Y)
        if sv is not None and ev is not None and pv is not None:
            trip.append((sv, ev, pv))
    if len(trip) < 15:
        continue
    S, E, P = zip(*trip)
    row = {"summer": Y, "stations": len(trip), "station_median_pct": round(median(S), 1), "era5land_median_pct": round(median(E), 1),
           "power_median_pct": round(median(P), 1), "typical_gap_era5land": round(median(abs(a - b) for a, b in zip(S, E)), 1),
           "typical_gap_power": round(median(abs(a - b) for a, b in zip(S, P)), 1),
           "rank_agreement_era5land": round(rank_corr(S, E), 2), "rank_agreement_power": round(rank_corr(S, P), 2)}
    yrs.append(row)
    print(f'{Y:6} {row["station_median_pct"]:8.0f} {row["era5land_median_pct"]:7.0f} {row["power_median_pct"]:6.0f} '
          f'{row["typical_gap_era5land"]:5.0f} {row["typical_gap_power"]:5.0f} {row["rank_agreement_era5land"]:6.2f} {row["rank_agreement_power"]:6.2f}')
with open(os.path.join(ROOT, "outputs", "station_rain_check_by_summer.csv"), "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(yrs[0])); wr.writeheader(); wr.writerows(yrs)
others = [r for r in yrs if r["summer"] != 2023]
print(f"\nAll summers except 2023: typical gap ERA5-Land {median(r['typical_gap_era5land'] for r in others):.0f} | "
      f"POWER {median(r['typical_gap_power'] for r in others):.0f} points; rank agreement ERA5-Land "
      f"{median(r['rank_agreement_era5land'] for r in others):.2f} | POWER {median(r['rank_agreement_power'] for r in others):.2f}")
