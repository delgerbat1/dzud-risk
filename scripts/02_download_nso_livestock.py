"""
02_download_nso_livestock.py  -  Phase 1, step 2

Downloads three NSO livestock tables for EVERY year and every
national / region / aimag / soum unit (bags are skipped for now):
  DT_NSO_1001_021V1  number of livestock (head counts)
  DT_NSO_1001_029V1  losses of adult animals
  DT_NSO_1001_013V3  livestock died from diseases

How it works:
  - Reads each table's description from the NSO data portal.
  - Asks for the data a few years at a time (the portal limits request size;
    if a request is too big it automatically asks for fewer years).
  - Saves every untouched answer in data/raw/nso/<table>/ (the evidence).
  - Joins them into one tidy file per table in data/interim/:
        one row = one species x one place x one year.
  - Prints checks: missing values, and whether soums add up to each aimag.

Only built-in Python tools; nothing to install.
Source: National Statistics Office of Mongolia (CC BY 4.0).
"""
import csv
import datetime
import json
import pathlib
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://data.1212.mn/api/v1/en/NSO/Industry,%20service/Livestock/"
TABLES = {"DT_NSO_1001_021V1": "livestock_count",
          "DT_NSO_1001_029V1": "adult_losses",
          "DT_NSO_1001_013V3": "disease_deaths"}
TODAY = datetime.date.today().isoformat()
START_CHUNK = 8          # years per request to begin with
PAUSE = 1.0              # seconds between requests, to be polite to the server


def ask(url, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "Content-Type": "application/json",
        "User-Agent": "dzud-risk student research (github.com/delgerbat1/dzud-risk)"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode("utf-8-sig"))


def level(code):
    if code == "0":
        return "national"
    return {1: "region", 3: "aimag", 5: "soum", 7: "bag"}.get(len(code), "other")


def find_var(meta, word):
    for var in meta["variables"]:
        if word.lower() in var["text"].lower():
            return var
    raise KeyError(f"no variable containing '{word}'")


def download_table(table, short):
    url = BASE + table + ".px"
    rawdir = ROOT / "data" / "raw" / "nso" / table
    rawdir.mkdir(parents=True, exist_ok=True)
    print(f"\n=== {table} ({short}) ===")
    meta = ask(url)
    (rawdir / f"metadata_{TODAY}.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    reg, yr = find_var(meta, "region"), find_var(meta, "year")
    others = [v for v in meta["variables"] if v is not reg and v is not yr]
    print("  title:", meta["title"][:90])
    print("  other variables:", [o["text"] for o in others])

    regions = [c for c in reg["values"] if len(c) <= 5]
    region_name = dict(zip(reg["values"], reg["valueTexts"]))
    year_text = dict(zip(yr["values"], yr["valueTexts"]))
    years = list(yr["values"])
    print(f"  {len(regions)} places (national/region/aimag/soum), {len(years)} years "
          f"({yr['valueTexts'][-1]}-{yr['valueTexts'][0]})")
    names = {o["code"]: dict(zip(o["values"], o["valueTexts"])) for o in others}

    rows, i, chunk = [], 0, START_CHUNK
    while i < len(years):
        part = years[i:i + chunk]
        body = {"query": [{"code": o["code"], "selection": {"filter": "item", "values": o["values"]}}
                          for o in others]
                + [{"code": reg["code"], "selection": {"filter": "item", "values": regions}},
                   {"code": yr["code"], "selection": {"filter": "item", "values": part}}],
                "response": {"format": "json"}}
        try:
            res = ask(url, body)
        except urllib.error.HTTPError as e:
            if chunk > 1:
                chunk = max(1, chunk // 2)
                print(f"  request too big ({e.code}); trying {chunk} year(s) at a time")
                time.sleep(PAUSE)
                continue
            raise
        label = f"{year_text[part[-1]]}-{year_text[part[0]]}"
        (rawdir / f"data_{label}_{TODAY}.json").write_text(
            json.dumps(res, ensure_ascii=False), encoding="utf-8")
        keys = [c["code"] for c in res["columns"] if c.get("type") != "c"]
        for d in res["data"]:
            k = dict(zip(keys, d["key"]))
            raw = d["values"][0]
            try:
                val = float(raw)
            except ValueError:
                val = None
            rc = k[reg["code"]]
            row = {"table_id": table}
            for o in others:
                row[o["text"].lower().replace(" ", "_")] = names[o["code"]][k[o["code"]]]
            row.update({"region_code": rc, "region_level": level(rc),
                        "region_name_mn": region_name[rc], "year": year_text[k[yr["code"]]],
                        "value_thousand_heads": val, "value_as_published": raw})
            rows.append(row)
        print(f"  got {label}: {len(res['data'])} cells")
        i += len(part)
        time.sleep(PAUSE)

    out = ROOT / "data" / "interim" / f"nso_{short}_soum_long.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"  saved {len(rows)} rows -> {out.relative_to(ROOT)}")
    return rows, others


def checks(rows, others, short):
    sp = others[0]["text"].lower().replace(" ", "_") if others else None
    miss = {}
    for r in rows:
        if r["value_thousand_heads"] is None:
            miss.setdefault(r["value_as_published"], 0)
            miss[r["value_as_published"]] += 1
    print(f"  missing/blank values by symbol: {miss or 'none'}")
    # soums vs aimag, Total species only
    tot = {}
    for r in rows:
        if sp and r[sp] != "Total":
            continue
        if r["region_level"] == "aimag":
            tot.setdefault((r["region_code"], r["year"]), [None, 0.0])[0] = r["value_thousand_heads"]
        elif r["region_level"] == "soum":
            t = tot.setdefault((r["region_code"][:3], r["year"]), [None, 0.0])
            t[1] += r["value_thousand_heads"] or 0
    bad = [(k, v) for k, v in tot.items() if v[0] is not None and abs(v[1] - v[0]) > 0.5]
    print(f"  aimag-years where soums don't add up (Total, >0.5 thousand): {len(bad)} of {len(tot)}")
    for (a, y), (aim, s) in sorted(bad)[:15]:
        print(f"    aimag {a} {y}: aimag={aim} soums={round(s, 3)}")
    return len(bad), miss


def main():
    summary = {}
    for table, short in TABLES.items():
        try:
            rows, others = download_table(table, short)
            summary[table] = checks(rows, others, short)
        except Exception as e:
            print(f"  FAILED: {type(e).__name__}: {e}")
            summary[table] = "FAILED"
    print("\nSUMMARY:")
    for t, s in summary.items():
        print(" ", t, s)


if __name__ == "__main__":
    main()
