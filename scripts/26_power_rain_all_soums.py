"""
26_power_rain_all_soums.py - Does the weather-rule result depend on which rain source we use?

Plain English:
  Our weather source is ERA5-Land. For summer 2023 it disagrees strongly with NASA POWER, satellite greenness and
  Mongolia's meteorology institute (D49). This script:
  1. Downloads NASA POWER monthly rainfall (PRECTOTCORR, 1991-2025) for every analysis soum, at the same point as
     the NDVI download. Saves after every batch, so it can be stopped and re-run (it skips soums it already has).
       python3 scripts/26_power_rain_all_soums.py --max 120     (download at most 120 soums this run)
  2. Turns it into June-August rain of the summer before each winter, as % of the soum's 1991-2020 average.
  3. Re-runs the chosen rule (D25: snow >= +4 cm vs normal OR previous summer rain < 70%) with POWER rain instead of
     ERA5-Land rain, and compares disasters caught, false payouts and how often it pays (all winters, and without
     2023/24). Also: how well the two rain sources agree, winter by winter.
  5. Fair comparison: POWER runs wetter than its own 1991-2020 normal in recent years, so a fixed 70% line fires
     rarely in ANY year. We (a) compare both sources summer by summer since 1991 (drift or one bad year?) and
     (b) re-set POWER's dry line so that, in winters other than 2023/24, it flags the same share of soum-winters
     as ERA5-Land's 70% line, then re-run the rule.
  Caveat (L26): POWER is on a ~0.5 x 0.625 degree grid (about 50 km), one point per soum; ERA5-Land is ~9 km and
  averaged over each soum. A robustness check, not a replacement.

Source: NASA Langley Research Center POWER Project (https://power.larc.nasa.gov), free, cite as in SOURCES.md.
Output: data/raw/power/power_prectotcorr_monthly_all_soums.json (raw), outputs/power_rain_soum_winters.csv,
        outputs/power_rule_comparison.csv, outputs/power_vs_era5_by_winter.csv, outputs/power_vs_era5_by_summer_1991_2025.csv
"""
import csv, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "power", "power_prectotcorr_monthly_all_soums.json")
SAMPLE = os.path.join(ROOT, "data", "raw", "power", "power_prectotcorr_monthly_sample.json")   # from script 25
NDVI_RAW = os.path.join(ROOT, "data", "raw", "ndvi", "ndvi_soum_summer_2000_2025.csv")
PANEL = os.path.join(ROOT, "data", "processed", "soum_panel_with_weather_2012_2025.csv")
OUT = os.path.join(ROOT, "outputs")
DAYS = {6: 30, 7: 31, 8: 31}


def get(code, lat, lon):
    url = ("https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=PRECTOTCORR&community=AG"
           f"&longitude={lon}&latitude={lat}&start=1991&end=2025&format=JSON")
    for a in range(5):
        try:
            return code, json.load(urllib.request.urlopen(url, timeout=120))["properties"]["parameter"]["PRECTOTCORR"]
        except Exception as e:
            print(f"   retry {code} ({e})"); time.sleep(10 * (a + 1))
    return code, None


def download(codes, pts, limit):
    raw = json.load(open(RAW)) if os.path.exists(RAW) else {}
    if os.path.exists(SAMPLE):                         # reuse the 55 soums script 25 already downloaded
        for c, d in json.load(open(SAMPLE)).items():
            if not c.startswith("_") and d and c not in raw:
                raw[c] = d
    todo = [c for c in codes if not raw.get(c)][:limit]
    print(f"{len(codes)} soums; {len(codes) - len([c for c in codes if not raw.get(c)])} already saved; downloading {len(todo)} now")
    os.makedirs(os.path.dirname(RAW), exist_ok=True)
    for i in range(0, len(todo), 20):                  # save every 20 soums
        with ThreadPoolExecutor(4) as ex:
            for c, d in ex.map(lambda c: get(c, *pts[c]), todo[i:i + 20]):
                if d:
                    raw[c] = d
        raw["_accessed"] = time.strftime("%Y-%m-%d")
        json.dump(raw, open(RAW, "w"))
        print(f"  saved {min(i + 20, len(todo))}/{len(todo)}")
    return raw


def main():
    limit = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 6
    pts = {}
    for r in csv.DictReader(open(NDVI_RAW, encoding="utf-8")):
        pts.setdefault(r["nso_code"], (r["latitude"], r["longitude"]))
    p = pd.read_csv(PANEL)
    p = p[(p.in_analysis == 1) & (p.is_ulaanbaatar == 0)].copy()
    codes = sorted({str(c) for c in p.code} & set(pts), key=int)
    raw = download(codes, pts, limit)
    missing = [c for c in codes if not raw.get(c)]
    if missing:
        print(f"\n{len(missing)} soums still to download. Run the same command again. (Analysis runs when all are in.)")
        return

    # 2. summer rain, % of 1991-2020 normal, summer Y-1 -> panel year Y
    rows = []
    for c in codes:
        yrs = {}
        for k, v in raw[c].items():
            y, m = int(k[:4]), int(k[4:])
            if m in DAYS and v is not None and v >= 0:
                yrs[y] = yrs.get(y, 0) + v * DAYS[m]
        normal = sum(yrs[y] for y in range(1991, 2021)) / 30
        for y in range(2011, 2025):
            rows.append({"code": int(c), "year": y + 1, "power_prev_summer_rain_mm": round(yrs[y], 1),
                         "power_prev_summer_rain_pct_normal": round(100 * yrs[y] / normal, 1)})
    pw = pd.DataFrame(rows)
    pw.to_csv(os.path.join(OUT, "power_rain_soum_winters.csv"), index=False)
    m = p.merge(pw, on=["code", "year"], how="left")
    assert m.power_prev_summer_rain_pct_normal.notna().all(), "some soum-winters have no POWER rain"

    # 3. the rule with each rain source
    m["disaster"] = m.total_mortality_pct >= 6
    snow = m.w_snow_anom_cm >= 4
    rules = {"ERA5-Land rain (D25, as published)": snow | (m.s_prev_summer_rain_pct_normal < 70),
             "NASA POWER rain": snow | (m.power_prev_summer_rain_pct_normal < 70),
             "snow only (no rain part)": snow}
    out = []
    for sample, keep in [("all winters", m.winter.notna()), ("without 2023/24", m.winter != "2023/24"),
                         ("only 2023/24", m.winter == "2023/24")]:
        d = m[keep]
        for name, r in rules.items():
            r = r[keep]
            out.append({"sample": sample, "rule": name, "soum_winters": len(d), "disasters": int(d.disaster.sum()),
                        "caught_pct": round(100 * (r & d.disaster).sum() / d.disaster.sum(), 1),
                        "false_payout_pct": round(100 * (r & ~d.disaster).sum() / r.sum(), 1) if r.sum() else None,
                        "pays_pct_of_winters": round(100 * r.mean(), 1)})
    o = pd.DataFrame(out)
    o = pd.concat([o, fair_comparison(m, raw, codes)], ignore_index=True)
    o.to_csv(os.path.join(OUT, "power_rule_comparison.csv"), index=False)
    print("\nAll rules:\n" + o.to_string(index=False))

    # 4. agreement winter by winter
    def rho(a, b):
        return a.rank().corr(b.rank())
    w = m.groupby("winter").apply(lambda d: pd.Series({
        "era5_median_pct": d.s_prev_summer_rain_pct_normal.median(),
        "power_median_pct": d.power_prev_summer_rain_pct_normal.median(),
        "era5_dry_share_pct": round(100 * (d.s_prev_summer_rain_pct_normal < 70).mean(), 1),
        "power_dry_share_pct": round(100 * (d.power_prev_summer_rain_pct_normal < 70).mean(), 1),
        "rank_corr_across_soums": round(rho(d.s_prev_summer_rain_pct_normal, d.power_prev_summer_rain_pct_normal), 2)}),
        include_groups=False)
    w.to_csv(os.path.join(OUT, "power_vs_era5_by_winter.csv"))
    print("\nERA5-Land vs NASA POWER, summer before each winter:\n" + w.to_string())
    print(f"\nDeaths vs summer rain (Spearman): ERA5-Land {rho(m.total_mortality_pct, m.s_prev_summer_rain_pct_normal):+.2f} | "
          f"NASA POWER {rho(m.total_mortality_pct, m.power_prev_summer_rain_pct_normal):+.2f}")


def fair_comparison(m, raw, codes):
    # (a) both sources, every summer 1991-2025, median soum % of its own 1991-2020 normal
    mon = pd.read_csv(os.path.join(ROOT, "data", "processed", "weather_monthly_1970_2025.csv"))
    mon = mon[(mon.level == "soum") & mon.code.astype(str).isin(codes)]
    mon["y"] = mon.month.str[:4].astype(int); mon["mo"] = mon.month.str[5:7].astype(int)
    e = mon[mon.mo.isin([6, 7, 8]) & mon.y.between(1991, 2025)].groupby(["code", "y"]).precip_mm.sum().unstack()
    e = e.div(e.loc[:, 1991:2020].mean(axis=1), axis=0) * 100
    pw = {}
    for c in codes:
        yrs = {}
        for k, v in raw[c].items():
            y, mo = int(k[:4]), int(k[4:])
            if mo in DAYS and v is not None and v >= 0:
                yrs[y] = yrs.get(y, 0) + v * DAYS[mo]
        pw[int(c)] = yrs
    pwd = pd.DataFrame(pw).T.sort_index(axis=1)
    pwd = pwd.div(pwd.loc[:, 1991:2020].mean(axis=1), axis=0) * 100
    yr = pd.DataFrame({"era5_median_pct": e.median().round(1), "power_median_pct": pwd.median().round(1)})
    yr["gap_power_minus_era5"] = (yr.power_median_pct - yr.era5_median_pct).round(1)
    yr.index.name = "summer"
    yr.to_csv(os.path.join(OUT, "power_vs_era5_by_summer_1991_2025.csv"))
    print("\nMedian soum summer rain, % of own 1991-2020 normal:\n" + yr.loc[[1991, 1995, 2000, 2005, 2010, 2015, 2018, 2020, 2021, 2022, 2023, 2024, 2025]].to_string())
    for a, b in [(1991, 2000), (2001, 2010), (2011, 2020), (2021, 2025)]:
        print(f"  {a}-{b}: average gap POWER - ERA5-Land = {yr.loc[a:b].gap_power_minus_era5.mean():+.1f} points")

    # (b) re-set POWER's dry line to flag the same share as ERA5-Land's 70% outside 2023/24
    ref = m[m.winter != "2023/24"]
    share = (ref.s_prev_summer_rain_pct_normal < 70).mean()
    cut = ref.power_prev_summer_rain_pct_normal.quantile(share)
    snow = m.w_snow_anom_cm >= 4
    r = snow | (m.power_prev_summer_rain_pct_normal < cut)
    out = []
    for sample, keep in [("all winters", m.winter.notna()), ("without 2023/24", m.winter != "2023/24"),
                         ("only 2023/24", m.winter == "2023/24")]:
        d, rr = m[keep], r[keep]
        out.append({"sample": sample, "rule": f"NASA POWER rain, dry line re-set to {cut:.0f}% (same share as ERA5-Land 70%)",
                    "soum_winters": len(d), "disasters": int(d.disaster.sum()),
                    "caught_pct": round(100 * (rr & d.disaster).sum() / d.disaster.sum(), 1),
                    "false_payout_pct": round(100 * (rr & ~d.disaster).sum() / rr.sum(), 1),
                    "pays_pct_of_winters": round(100 * rr.mean(), 1)})
    o = pd.DataFrame(out)
    print(f"\nERA5-Land 70% line flags {100 * share:.1f}% of soum-winters outside 2023/24; POWER line with the same share: {cut:.1f}%")
    print(o.to_string(index=False))
    return o


if __name__ == "__main__":
    main()
