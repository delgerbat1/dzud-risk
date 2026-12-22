"""
31_tidy_nso_extra.py - Turn every table downloaded by script 28 into a tidy CSV.

Plain English:
  For each table in data/raw/nso_extra/: reads all its raw parts (JSON-stat) and writes one tidy file in
  data/processed/extra/<name>.csv, one row per place x period x category, with columns:
    place_code, place_name_en, place_name_mn, level (national/region/aimag/soum/station/other), aimag_code,
    one pair of columns per other dimension (<dim>_en, <dim>_mn), period (as NSO writes it: 2024, 2024-3, 2024-05),
    year, value.
  Mongolian labels come from the Mongolian version of each table description (fetched once, saved as meta_mn_*.json).
  Values NSO leaves blank ("..") are dropped; how many is reported. Labels are stripped of NSO's indentation; the
  indentation depth (sub-items) is kept as <dim>_depth where a dimension has sub-items.
  Also writes data/processed/extra/_manifest.csv: one row per table with title, rows, places, levels, periods.
"""
import csv, glob, json, os, re, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "nso_extra")
OUT = os.path.join(ROOT, "data", "processed", "extra")
TREE = json.load(open(os.path.join(ROOT, "data", "raw", "nso_catalogue", "tree.json"), encoding="utf-8"))["tables"]
PLACE_WORDS = re.compile(r"region|aimag|soum|bag|capital|station|location", re.I)
TIME_WORDS = re.compile(r"^(year|month|quarter|улирал|он|сар)$", re.I)


def mn_meta(folder, tid):
    got = glob.glob(os.path.join(folder, "meta_mn_*.json"))
    if got:
        return json.load(open(got[0], encoding="utf-8"))
    url = "https://data.1212.mn/api/v1/mn/NSO/" + urllib.parse.quote(TREE[tid]["path"] + tid, safe="/")
    m = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "dzud-risk"}), timeout=60)
                   .read().decode("utf-8-sig"))
    json.dump(m, open(os.path.join(folder, f"meta_mn_{time.strftime('%Y-%m-%d')}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    time.sleep(0.5)
    return m


def level(code, is_station):
    if is_station:
        return "station" if not re.search(r"region|total", code, re.I) else "other"
    if code == "0":
        return "national"
    return {1: "region", 3: "aimag", 5: "soum", 7: "bag"}.get(len(code), "other") if code.isdigit() else "other"


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:30] or "dim"


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    for folder in sorted(glob.glob(os.path.join(RAW, "DT_*"))):
        tid = os.path.basename(folder) + ".px"
        done = [f for f in os.listdir(folder) if f.startswith("COMPLETE_")]
        if not done:
            continue
        name, title = open(os.path.join(folder, done[0]), encoding="utf-8").read().splitlines()[:2]
        en = json.load(open(sorted(glob.glob(os.path.join(folder, "meta_2*.json")))[0], encoding="utf-8"))
        mn = mn_meta(folder, tid)
        vars_en = {v["code"]: v for v in en["variables"]}
        vars_mn = {v["code"]: v for v in mn["variables"]}
        tcode = next((v["code"] for v in en["variables"] if v.get("time") or TIME_WORDS.match(v["text"].strip())),
                     en["variables"][-1]["code"])
        pcode = next((v["code"] for v in en["variables"] if v["code"] != tcode and PLACE_WORDS.search(v["text"])), None)
        is_station = bool(pcode and re.search(r"station", vars_en[pcode]["text"], re.I))
        others = [c for c in vars_en if c not in (tcode, pcode)]
        lab = lambda vs, c, code: dict(zip(vs[c]["values"], vs[c]["valueTexts"])).get(code, "")
        depth_dims = [c for c in others if any(t != t.lstrip() for t in vars_en[c]["valueTexts"])]
        cols = ["place_code", "place_name_en", "place_name_mn", "level", "aimag_code"]
        for c in others:
            cols += [f"{slug(vars_en[c]['text'])}_en", f"{slug(vars_en[c]['text'])}_mn"] + \
                    ([f"{slug(vars_en[c]['text'])}_depth"] if c in depth_dims else [])
        cols += ["period", "year", "value"]
        rows, blank, places, periods = [], 0, set(), set()
        for part in sorted(glob.glob(os.path.join(folder, "part*.json"))):
            d = json.load(open(part, encoding="utf-8-sig"))
            ids, sizes = d["id"], d["size"]
            idx = {i: sorted(d["dimension"][i]["category"]["index"].items(), key=lambda kv: kv[1]) for i in ids}
            vals = d["value"]
            n = 1
            for s_ in sizes:
                n *= s_
            for flat in range(n):
                v = vals[flat] if isinstance(vals, list) else vals.get(str(flat))
                if v is None:
                    blank += 1; continue
                rem, pos = flat, {}
                for i, s_ in zip(reversed(ids), reversed(sizes)):
                    pos[i] = idx[i][rem % s_][0]; rem //= s_
                r = {}
                if pcode:
                    pc = pos[pcode]; lv = level(pc, is_station) if not is_station else level(lab(vars_en, pcode, pc), True)
                    r.update(place_code=pc, place_name_en=lab(vars_en, pcode, pc).strip(), place_name_mn=lab(vars_mn, pcode, pc).strip(),
                             level=lv, aimag_code=pc[:3] if pc.isdigit() and len(pc) >= 3 else "")
                    places.add(pc)
                else:
                    r.update(place_code="0", place_name_en="Mongolia", place_name_mn="Монгол Улс", level="national", aimag_code="")
                for c in others:
                    t = lab(vars_en, c, pos[c]); k = slug(vars_en[c]["text"])
                    r[f"{k}_en"] = t.strip(); r[f"{k}_mn"] = lab(vars_mn, c, pos[c]).strip()
                    if c in depth_dims:
                        r[f"{k}_depth"] = (len(t) - len(t.lstrip())) // 1
                per = lab(vars_en, tcode, pos[tcode]).strip()
                periods.add(per)
                r.update(period=per, year=per[:4] if per[:4].isdigit() else "", value=v)
                rows.append(r)
        with open(os.path.join(OUT, f"{name}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
        lv = sorted({r["level"] for r in rows})
        per = sorted(periods)
        manifest.append({"name": name, "table_id": tid.replace(".px", ""), "title_en": title, "title_mn": TREE[tid]["title_mn"],
                         "rows": len(rows), "blank_dropped": blank, "places": len(places),
                         "soums": sum(1 for p in places if p.isdigit() and len(p) == 5),
                         "levels": "/".join(lv), "first_period": per[0] if per else "", "last_period": per[-1] if per else "",
                         "nso_updated": TREE[tid].get("updated", ""), "source_url": "https://data.1212.mn/pxweb/en/NSO/" +
                         urllib.parse.quote(TREE[tid]["path"].replace("/", "__") + tid)})
        print(f"  {name:42} {len(rows):>7} rows  {manifest[-1]['levels']:32} {manifest[-1]['first_period']}..{manifest[-1]['last_period']}  (blank dropped {blank})")
    with open(os.path.join(OUT, "_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0])); w.writeheader(); w.writerows(manifest)
    print(f"{len(manifest)} tables -> data/processed/extra/")


if __name__ == "__main__":
    main()
