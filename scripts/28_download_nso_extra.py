"""
28_download_nso_extra.py - Download every other NSO table relevant to dzud, livestock, herders, fodder, disasters,
insurance and weather (chosen from the catalogue map made by script 27; see DECISIONS D55).

Plain English:
  For each table in TABLES below: read its description from the NSO portal, ask for ALL values of every variable
  (places: national, region, aimag and soum; bag level skipped, as in script 02), and save the untouched answer
  (JSON-stat) in data/raw/nso_extra/<table>/ with today's date. If the portal says a request is too big, the
  script asks for fewer periods at a time. Tables already saved today are skipped, so it can be re-run.
  Nothing is cleaned here; each table gets its own cleaning and verification step later.
Source: National Statistics Office of Mongolia (data.1212.mn), CC BY 4.0.
Run: python3 scripts/28_download_nso_extra.py   (repeat until it says "all done")
"""
import datetime, json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "raw", "nso_extra")
INV = os.path.join(ROOT, "data", "raw", "nso_catalogue", "tree.json")
API = "https://data.1212.mn/api/v1/en/NSO/"
TODAY = datetime.date.today().isoformat()
STOP_AT = time.time() + float(os.environ.get("MAX_SECONDS", "160"))

# table id: short name (group)
TABLES = {
    # soum level
    "DT_NSO_1001_006V2.px": "young_survival_soum", "DT_NSO_1001_015V3.px": "miscarriages_soum",
    "DT_NSO_1001_016V3.px": "barren_females_soum", "DT_NSO_1001_024V1.px": "breeding_stock_soum",
    "DT_NSO_1001_052V2.px": "yak_soum", "DT_NSO_1001_022V1.px": "herdsmen_soum",
    "DT_NSO_1001_022V4.px": "livestock_owning_households_soum"   # NSO title says herder households; its own note: households with livestock (D57), "DT_NSO_1001_025V1.px": "herding_household_indicators_soum",
    "DT_NSO_1001_044V1.px": "wells_reservoirs_soum", "DT_NSO_1001_030V1.px": "domestic_animals_soum",
    # aimag level
    "DT_NSO_1001_011V1.px": "adult_losses_by_quarter_aimag", "DT_NSO_1001_008V1.px": "young_survival_by_quarter_aimag",
    "DT_NSO_1001_007V1.px": "survival_rate_per_100_females_aimag", "DT_NSO_1001_031V1.px": "herd_size_groups_aimag",
    "DT_NSO_1001_040V2.px": "livestock_product_prices_monthly_aimag", "DT_NSO_1002_007V1.px": "hay_and_fodder_aimag",
    "DT_NSO_1002_008V1.px": "handmade_fodder_aimag", "DT_NSO_1002_004V1.px": "sown_area_incl_fodder_crops_aimag",
    "DT_NSO_2400_029V2.px": "agricultural_land_aimag", "DT_NSO_2300_024V1.px": "livestock_theft_aimag",
    # national
    "DT_NSO_2400_012V1.px": "disasters_damages_monthly_national", "DT_NSO_0700_025V4.px": "insurance_premiums_quarterly",
    "DT_NSO_0700_025V5.px": "insurance_compensation_quarterly", "DT_NSO_2023_001V04.px": "livestock_asset_account",
    # weather stations
    "DT_NSO_2400_026V1.px": "station_precipitation_monthly", "DT_NSO_2400_022V2.px": "station_temperature_monthly",
    "DT_NSO_2400_028V2.px": "station_snowstorm_days_monthly",
    # historical (to 1992)
    "DT_NSO_0100_01T04.px": "hist_livestock_by_aimag_1918_1992", "DT_NSO_0100_01T015.px": "hist_hay_fodder_1940_1992",
    "DT_NSO_0100_01T05.px": "hist_young_reared_1933_1992",
}


def req(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json",
                                                        "User-Agent": "dzud-risk open data project"})
    with urllib.request.urlopen(r, timeout=60) as f:
        time.sleep(1.0)                                  # polite pause
        return f.read()


def place_var(v):
    return any(re.fullmatch(r"\d{1,7}", c or "") for c in v["values"]) and len(v["values"]) > 5 and \
        re.search(r"aimag|region|soum|bag|capital|territor|administrative|location|khoroo", v["text"], re.I)


def time_var(meta):
    for v in meta["variables"]:
        if v.get("time") or re.search(r"^(year|month|quarter|time|period|он|сар|улирал)", v["text"], re.I):
            return v
    return meta["variables"][-1]


def main():
    tree = json.load(open(INV, encoding="utf-8"))["tables"]
    done = 0
    for tid, name in TABLES.items():
        folder = os.path.join(OUT, tid.replace(".px", ""))
        if os.path.isdir(folder) and any(f.startswith("COMPLETE_") for f in os.listdir(folder)):   # saved on any date
            done += 1; continue
        if time.time() > STOP_AT:
            break
        url = API + urllib.parse.quote(tree[tid]["path"] + tid, safe="/")
        meta = json.loads(req(url).decode("utf-8-sig"))
        os.makedirs(folder, exist_ok=True)
        json.dump(meta, open(os.path.join(folder, f"meta_{TODAY}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        sel = {}
        for v in meta["variables"]:
            vals = v["values"]
            if place_var(v):
                vals = [c for c in vals if not re.fullmatch(r"\d+", c) or len(c) <= 5]   # drop bag level
            sel[v["code"]] = vals
        tv = time_var(meta)
        periods = sel[tv["code"]]
        prog_p = os.path.join(folder, "progress.json")
        prog = json.load(open(prog_p)) if os.path.exists(prog_p) else {"i": 0, "part": 0, "step": 6}
        while prog["i"] < len(periods):
            if time.time() > STOP_AT:
                json.dump(prog, open(prog_p, "w")); print(f"  {tid}: paused at {prog['i']}/{len(periods)} periods"); break
            chunk = periods[prog["i"]:prog["i"] + prog["step"]]
            q = {"query": [{"code": k, "selection": {"filter": "item", "values": (chunk if k == tv["code"] else v)}}
                           for k, v in sel.items()], "response": {"format": "json-stat2"}}
            try:
                body = req(url, q)
            except urllib.error.HTTPError as e:
                if e.code in (403, 413, 400) and prog["step"] > 1:   # too big: fewer periods per request
                    prog["step"] = max(1, prog["step"] // 2); continue
                raise
            prog["part"] += 1
            open(os.path.join(folder, f"part{prog['part']:03d}_{TODAY}.json"), "wb").write(body)
            prog["i"] += len(chunk); json.dump(prog, open(prog_p, "w"))
        if prog["i"] < len(periods):
            break
        part = prog["part"]
        open(os.path.join(folder, f"COMPLETE_{TODAY}"), "w").write(f"{name}\n{tree[tid]['title_en']}\n{url}\n")
        done += 1
        print(f"  {tid:24} {name:42} {part} file(s)")
    print(f"{done} of {len(TABLES)} tables saved" + (" - all done" if done == len(TABLES) else " - run again"))


if __name__ == "__main__":
    import urllib.error
    main()
