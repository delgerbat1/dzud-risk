"""20_insurance_uptake.py - how many herders have actually bought index-based livestock insurance.

Plain English:
  1. Downloads two official tables from the National Statistics Office database (data.1212.mn):
       - DT_NSO_0700_007V2: households insured, animals insured and premiums paid, by soum and year (2010-).
       - DT_NSO_1001_027V1: number of herder households, by soum and year.
     Each download is saved unchanged in data/raw/nso/ (with today's date), so the numbers can be traced.
     If a saved copy already exists, it is reused instead of downloading again.
  2. Builds one tidy table, data/processed/insurance_uptake_2010_2025.csv, with one row per place and year:
       insured households, insured animals, premiums, herder households, and the share insured.
  3. Adds the winter each policy year covers. A policy bought in year Y (January-June) covers the
     winter Y/Y+1 and is paid in autumn Y+1, so policy year 2023 goes with our panel year 2024 (winter 2023/24).
     Check: 22,033 households were paid in 2024 = 62% of the 35,703 insured in 2023, as reported in the news.
  4. Prints the national series and checks it against figures published elsewhere.
  5. Reality check: applies the law's payout formula to our soum death rates and compares the total
     with what was actually paid (saved to outputs/insurance_reality_check.csv).

Units: premiums in the NSO table are in thousand MNT (we also give million MNT).
       Herder households in the NSO table are in thousand households; we convert them to households.
"""
import csv, json, os, sys, datetime, urllib.request, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "nso")
OUT = os.path.join(ROOT, "data", "processed", "insurance_uptake_2010_2025.csv")
API = "https://data.1212.mn/api/v1/mn/NSO"
TABLES = {
    "insurance": ("Economy, environment/Money and Finance/DT_NSO_0700_007V2.px", "DT_NSO_0700_007V2"),
    "herders": ("Population, household/3_Herdsmen/DT_NSO_1001_027V1.px", "DT_NSO_1001_027V1"),
}
FIRST_YEAR = 2010


def url(path):
    return API + "/" + urllib.request.quote(path)


def fetch(key):
    """Return the JSON-stat table, from a saved raw copy if one exists, else from the API."""
    path, tid = TABLES[key]
    saved = sorted(glob.glob(os.path.join(RAW, f"{tid}_*.json")))
    if saved:
        print(f"  using saved copy {os.path.basename(saved[-1])}")
        return json.load(open(saved[-1], encoding="utf-8"))
    meta = json.load(urllib.request.urlopen(url(path), timeout=60))
    query = []
    for v in meta["variables"]:
        vals = v["values"]
        if v["code"] == "Бүс":            # keep the nation, aimags (3 digits) and soums (5 digits); drop bags
            vals = [c for c in vals if len(c) in (1, 3, 5)]
        if v["code"] == "Он":
            vals = [c for c, t in zip(v["values"], v["valueTexts"]) if int(t) >= FIRST_YEAR]
        query.append({"code": v["code"], "selection": {"filter": "item", "values": vals}})
    body = json.dumps({"query": query, "response": {"format": "json-stat2"}}).encode()
    req = urllib.request.Request(url(path), data=body, headers={"Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req, timeout=180))
    os.makedirs(RAW, exist_ok=True)
    out = os.path.join(RAW, f"{tid}_{datetime.date.today().isoformat()}.json")
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"  downloaded and saved {os.path.basename(out)}")
    return data


def cells(d):
    """Yield (labels dict, value) for every cell of a JSON-stat2 table."""
    ids, size, dims = d["id"], d["size"], d["dimension"]
    cats = []
    for k in ids:
        idx = dims[k]["category"]["index"]
        order = sorted(idx, key=lambda c: idx[c])
        cats.append([(c, dims[k]["category"]["label"][c]) for c in order])
    vals = d["value"]
    n = len(vals)
    for flat in range(n):
        rem, pos = flat, []
        for s in reversed(size):
            pos.append(rem % s); rem //= s
        pos.reverse()
        yield {k: cats[i][pos[i]] for i, k in enumerate(ids)}, vals[flat]


def level(code):
    return {1: "national", 3: "aimag", 5: "soum"}.get(len(code))


def main():
    print("Insurance table:")
    ins = fetch("insurance")
    print("Herder households table:")
    hh = fetch("herders")

    rows = {}
    names = {}
    for lab, v in cells(ins):
        code, name = lab["Бүс"]; year = int(lab["Он"][1]); ind = lab["Үзүүлэлт"][1]
        if level(code) is None or code == "1" or (len(code) == 1 and code != "0"):
            continue                                   # skip the five regions (бүс), keep code 0 = nation
        r = rows.setdefault((code, year), {})
        names[code] = name
        key = {"Даатгалд хамрагдсан өрх": "insured_households", "Даатгуулсан малын тоо": "insured_animals",
               "Хураамжийн орлого": "premium_thousand_mnt"}[ind]
        r[key] = v
    for lab, v in cells(hh):
        code, name = lab["Бүс"]; year = int(lab["Он"][1])
        if (code, year) in rows:
            # the herder table is in THOUSAND households (unit "Мянган өрх", 3 decimals): convert to households
            rows[(code, year)]["herder_households"] = round(v * 1000) if v is not None else None

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cols = ["level", "code", "name_mn", "policy_year", "covers_winter", "panel_year", "insured_households",
            "insured_animals", "premium_thousand_mnt", "premium_million_mnt", "herder_households",
            "uptake_pct", "premium_per_household_mnt"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(cols)
        for (code, year), r in sorted(rows.items(), key=lambda kv: (len(kv[0][0]), kv[0][0], kv[0][1])):
            ih, ia, pr, hhn = (r.get(k) for k in ("insured_households", "insured_animals", "premium_thousand_mnt", "herder_households"))
            up = round(100 * ih / hhn, 2) if ih is not None and hhn else None
            pph = round(pr * 1000 / ih) if pr is not None and ih else None
            w.writerow([level(code), code, names[code], year, f"{year}/{str(year + 1)[-2:]}", year + 1,
                        ih, ia, pr, round(pr / 1000, 1) if pr is not None else None, hhn, up, pph])
    print(f"saved {os.path.relpath(OUT, ROOT)} ({len(rows)} rows)")

    # national series and checks against figures published elsewhere
    nat = {y: r for (c, y), r in rows.items() if c == "0"}
    print("\npolicy year | insured households | herder households | uptake | premiums (million MNT)")
    for y in sorted(nat):
        r = nat[y]; hhn = r.get("herder_households")
        up = f"{100 * r['insured_households'] / hhn:5.1f}%" if hhn else "   n/a"
        print(f"  {y}      | {r['insured_households']:>8,.0f}          | {hhn or 0:>8,.0f}          | {up} | {r['premium_thousand_mnt'] / 1000:>8,.1f}")
    checks = [  # (year, field, published value, source)
        (2012, "insured_households", 16000, "DeAngelis 2013 (CDKN): about 16,000 policies in 2012"),
        (2015, "insured_households", 10317, "Mongolian Re 2015 activity report"),
        (2020, "insured_households", 28526, "NSO 2020 activity report"),
        (2020, "premium_thousand_mnt", 3478000, "NSO 2020 activity report: 3,478 million MNT"),
        (2023, "premium_thousand_mnt", 4965484.3, "Parliament cost study (lawforum 4624), Table 1"),
        (2024, "premium_per_household", 174023, "Parliament cost study (lawforum 5487), Table 1.1"),
    ]
    for y in nat:
        nat[y]["premium_per_household"] = nat[y]["premium_thousand_mnt"] * 1000 / nat[y]["insured_households"]
    print("\nChecks against published figures:")
    for y, k, pub, src in checks:
        got = nat[y][k]; diff = 100 * (got - pub) / pub
        print(f"  {y} {k}: table {got:,.0f} vs published {pub:,.0f} ({diff:+.2f}%)  [{src}]")


# ---------------------------------------------------------------------------------------------
# Reality check: apply the law's payout formula to our soum death rates and compare with what was paid.
#   payout = insured value x (soum death rate - threshold)      (law art. 4.1.1)
#   insured value per soum = premiums / national premium rate. The rate (3.33%) is national premiums
#   divided by national insured value in 2023 (parliament cost study, lawforum.parliament.mn/files/4624, Table 1).
#   Threshold 6% (in force for policies bought before 2026).
#   Insured value is split across species by each soum's herd mix in sheep units (UNVERIFIED factors, see D30).
# Simplifications (see LIMITATIONS L21): one premium rate for every soum; thresholds were 6% nearly everywhere
# but set per soum; real insured species mix per soum is not public.
PANEL = os.path.join(ROOT, "data", "processed", "soum_panel_with_weather_2012_2025.csv")
CHECK_OUT = os.path.join(ROOT, "outputs", "insurance_reality_check.csv")
RATE = 4965484303 / 149082650669.64
SU = {"horse": 7, "cattle": 6, "camel": 5, "sheep": 1, "goat": 0.9}
PAID = {2024: (16.8e9, "itoim.mn/a/2024/10/10/economy/rot; mongolianre.com/files/bonz2024.pdf")}


def num(x):
    return float(x) if x not in ("", None) else None


def reality_check():
    ins = {}
    for r in csv.DictReader(open(OUT, encoding="utf-8")):
        if r["level"] == "soum":
            ins[(r["code"], int(r["policy_year"]))] = r
    panel = [r for r in csv.DictReader(open(PANEL, encoding="utf-8")) if r["is_ulaanbaatar"] == "0"]
    out = []
    for Y in sorted({int(r["year"]) for r in panel}):
        est = est_sp = 0.0; n = 0; hit = [0, 0, 0]
        for r in panel:
            if int(r["year"]) != Y:
                continue
            i = ins.get((r["code"], Y - 1))           # policies bought the year before cover this winter
            if not i or not i["premium_thousand_mnt"]:
                continue
            n += 1
            val = float(i["premium_thousand_mnt"]) * 1000 / RATE
            m = num(r["total_mortality_pct"])
            if m is not None:
                est += val * max(0, m - 6) / 100
            w = {k: (num(r[f"{k}_head_start"]) or 0) * f for k, f in SU.items()}; W = sum(w.values())
            for k in SU:
                ms = num(r[f"{k}_mortality_pct"])
                if W and ms is not None:
                    est_sp += val * w[k] / W * max(0, ms - 6) / 100
            if m is not None and m >= 30 and i["herder_households"]:
                hit[0] += 1; hit[1] += float(i["insured_households"]); hit[2] += float(i["herder_households"])
        paid, src = PAID.get(Y, (None, ""))
        out.append({"panel_year": Y, "winter": f"{Y - 1}/{str(Y)[-2:]}", "soums_matched": n,
                    "est_payout_bn_mnt_total_rate": round(est / 1e9, 2), "est_payout_bn_mnt_by_species": round(est_sp / 1e9, 2),
                    "actual_payout_bn_mnt": paid / 1e9 if paid else "", "actual_source": src,
                    "soums_30pct_deaths": hit[0], "insured_hh_in_those_soums": int(hit[1]),
                    "herder_hh_in_those_soums": int(hit[2]),
                    "pct_insured_in_those_soums": round(100 * hit[1] / hit[2], 1) if hit[2] else ""})
    os.makedirs(os.path.dirname(CHECK_OUT), exist_ok=True)
    with open(CHECK_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(f"\nReality check (saved {os.path.relpath(CHECK_OUT, ROOT)}):")
    for o in out:
        line = f"  {o['winter']}: estimated payout ₮{o['est_payout_bn_mnt_total_rate']}bn (by species ₮{o['est_payout_bn_mnt_by_species']}bn)"
        if o["actual_payout_bn_mnt"]:
            line += f" vs actually paid ₮{o['actual_payout_bn_mnt']}bn"
        if o["soums_30pct_deaths"]:
            line += f"; {o['soums_30pct_deaths']} soums with 30%+ deaths, {o['pct_insured_in_those_soums']}% of their herder households insured"
        print(line)

    # did people stop insuring after the 2023/24 dzud? policy year 2023 vs 2024, grouped by 2023/24 death rate
    print("\nInsured households, policy year 2023 -> 2024, by how hard the soum was hit in 2023/24:")
    groups = {}
    for r in panel:
        if r["year"] != "2024" or not r["total_mortality_pct"]:
            continue
        a, b = ins.get((r["code"], 2023)), ins.get((r["code"], 2024))
        if not a or not b or not a["insured_households"]:
            continue
        m = float(r["total_mortality_pct"])
        g = "30%+" if m >= 30 else "6-30%" if m >= 6 else "under 6%"
        x = groups.setdefault(g, [0, 0.0, 0.0]); x[0] += 1; x[1] += float(a["insured_households"]); x[2] += float(b["insured_households"])
    for g in ("under 6%", "6-30%", "30%+"):
        n, a, b = groups[g]
        print(f"  deaths {g:8}: {n:3} soums, {a:,.0f} -> {b:,.0f} ({100 * (b - a) / a:+.0f}%)")


if __name__ == "__main__":
    main()
    reality_check()
