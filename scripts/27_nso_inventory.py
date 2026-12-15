"""
27_nso_inventory.py - Map NSO's whole open-data catalogue and flag every table about dzud, livestock, herders,
fodder, pasture, insurance or disasters.

Plain English:
  1. Walks the folder tree of the NSO PxWeb portal (data.1212.mn) and lists every table, with its English and
     Mongolian title. (Folders only; quick.)
  2. Flags tables whose title matches dzud-related words in English or Mongolian.
  3. For flagged tables only, reads the table description: which years, which variables, and the lowest geographic
     level (national / region / aimag / soum / bag), and the last-updated date.
  Saves progress in data/raw/nso_catalogue/ so it can stop and restart. Waits between requests (polite to NSO).
Output: outputs/nso_inventory.csv (all tables, relevant ones first) and outputs/nso_inventory_relevant.csv
Source: National Statistics Office of Mongolia, CC BY 4.0. Run: python3 scripts/27_nso_inventory.py
"""
import csv, json, os, re, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "raw", "nso_catalogue")
API = "https://data.1212.mn/api/v1/{lang}/NSO/"
PAUSE = 0.4
STOP_AT = time.time() + float(os.environ.get("MAX_SECONDS", "160"))
EN = re.compile(r"livestock|animal|herd|cattle|sheep|goat|camel|horse|yak|dzud|insur|hay\b|fodder|forage|pastur|"
                r"disaster|emergenc|hazard|wool|cashmere|milk|meat|young|veterin|well|agricultur|harvest|natural phenomen|"
                r"loss", re.I)
MN = re.compile(r"мал|малчин|зуд|даатга|өвс|тэжээл|бэлчээр|гамшиг|хорогд|төл|ноолуур|ноос|сүү|мах|аюулт|худаг|"
                r"мал эмнэлэг|хадлан", re.I)


def get(lang, path):
    url = API.format(lang=lang) + urllib.parse.quote(path, safe="/")
    for a in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dzud-risk open data project"})
            with urllib.request.urlopen(req, timeout=20) as r:
                time.sleep(PAUSE)
                return json.loads(r.read().decode("utf-8-sig"))
        except Exception as e:
            time.sleep(3 * (a + 1)); err = e
    raise RuntimeError(f"{url}: {err}")


def load(name, default):
    p = os.path.join(CACHE, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def save(name, obj):
    os.makedirs(CACHE, exist_ok=True)
    json.dump(obj, open(os.path.join(CACHE, name), "w", encoding="utf-8"), ensure_ascii=False)


def walk():
    st = load("tree.json", {"todo": [""], "tables": {}, "done": False})
    while st["todo"] and time.time() < STOP_AT:
        path = st["todo"].pop(0)
        try:
            en, mn = get("en", path), get("mn", path)
        except Exception as e:
            st.setdefault("failed", {})[path] = st.get("failed", {}).get(path, 0) + 1
            if st["failed"][path] < 3:
                st["todo"].append(path)
            print("  skipped for now:", path[:80]); save("tree.json", st); continue
        mn_text = {x["id"]: x["text"] for x in mn}
        for x in en:
            sub = path + x["id"] + ("/" if x["type"] == "l" else "")
            if x["type"] == "l":
                st["todo"].append(sub)
            elif x["type"] == "t":
                st["tables"][x["id"]] = {"path": path, "title_en": x["text"], "title_mn": mn_text.get(x["id"], ""),
                                         "updated": x.get("updated", "")}
        save("tree.json", st)
    st["done"] = not st["todo"]
    save("tree.json", st)
    return st


def level_of(code):
    return {0: "national", 1: "region", 3: "aimag", 5: "soum", 7: "bag"}.get(0 if code == "0" else len(code), "other")


def describe(tables):
    meta = load("meta.json", {})
    for tid, t in tables.items():
        if tid in meta or not t["relevant"]:
            continue
        if time.time() > STOP_AT:
            break
        try:
            m = get("en", t["path"] + tid)
        except Exception as e:
            meta[tid] = {"error": str(e)}; continue
        info = {"variables": [v["text"] for v in m["variables"]]}
        for v in m["variables"]:
            if v.get("time") or re.search(r"year|month|quarter|period", v["text"], re.I):
                info["periods"] = f'{v["valueTexts"][0]} .. {v["valueTexts"][-1]} ({len(v["values"])})'
            codes = v["values"]
            if any(re.fullmatch(r"\d{1,7}", c or "") for c in codes) and len(codes) > 5 and \
               re.search(r"aimag|region|soum|bag|capital|territor|administrative|location", v["text"], re.I):
                lv = sorted({level_of(c) for c in codes if re.fullmatch(r"\d+", c)},
                            key=["national", "region", "aimag", "soum", "bag", "other"].index)
                info["levels"] = "/".join(lv); info["n_places"] = len(codes)
        meta[tid] = info
        save("meta.json", meta)
    return meta


def main():
    st = walk()
    print(f"catalogue walk {'complete' if st['done'] else 'in progress'}: {len(st['tables'])} tables found, "
          f"{len(st['todo'])} folders left")
    for tid, t in st["tables"].items():
        t["relevant"] = bool(EN.search(t["title_en"]) or MN.search(t["title_mn"]))
    if not st["done"]:
        print("Run again to continue."); return
    meta = describe(st["tables"])
    rel = [k for k, t in st["tables"].items() if t["relevant"]]
    left = [k for k in rel if k not in meta]
    print(f"relevant tables: {len(rel)}; described: {len(rel) - len(left)}; left: {len(left)}")
    rows = []
    for tid, t in st["tables"].items():
        m = meta.get(tid, {})
        rows.append({"table_id": tid, "relevant": int(t["relevant"]), "folder": t["path"].rstrip("/"),
                     "title_en": t["title_en"], "title_mn": t["title_mn"], "updated": t["updated"],
                     "periods": m.get("periods", ""), "levels": m.get("levels", ""), "n_places": m.get("n_places", ""),
                     "variables": " | ".join(m.get("variables", [])),
                     "url": "https://data.1212.mn/pxweb/en/NSO/" + urllib.parse.quote(t["path"].replace("/", "__") + tid)})
    rows.sort(key=lambda r: (-r["relevant"], r["folder"], r["table_id"]))
    os.makedirs(os.path.join(ROOT, "outputs"), exist_ok=True)
    for name, rr in [("nso_inventory.csv", rows), ("nso_inventory_relevant.csv", [r for r in rows if r["relevant"]])]:
        with open(os.path.join(ROOT, "outputs", name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rr)
    if left:
        print("Run again to describe the rest.")
    else:
        print("Saved outputs/nso_inventory.csv and outputs/nso_inventory_relevant.csv")


if __name__ == "__main__":
    main()
