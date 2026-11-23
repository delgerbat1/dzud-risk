"""
05_draft_map.py  -  DRAFT preview map (not the final website)

Draws every soum for winters 2011/12 to 2024/25 (slider), coloured by a
chosen layer: share of animals that died, snow anomaly, temperature anomaly,
or the previous summer's rain (% of normal).
Output: outputs/draft_map.html  (open it by double-clicking; works offline)

Steps: simplify the soum shapes (fewer points, so the file is small),
project longitude/latitude onto a flat picture, join the soum panel via the
crosswalk, and write one HTML file with the shapes and numbers inside.
"""
import csv
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
K = 60.0
COS = math.cos(math.radians(47))


def xy(lon, lat):
    return ((lon - 87.5) * COS * K, (52.3 - lat) * K)


def simplify(pts, tol):
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dmax, idx = 0, 0
    for i in range(1, len(pts) - 1):
        x0, y0 = pts[i]
        den = math.hypot(y2 - y1, x2 - x1)
        if den < 1e-9:   # closed ring: first point == last point
            d = math.hypot(x0 - x1, y0 - y1)
        else:
            d = abs((y2 - y1) * x0 - (x2 - x1) * y0 + x2 * y1 - y2 * x1) / den
        if d > dmax:
            dmax, idx = d, i
    if dmax > tol:
        return simplify(pts[:idx + 1], tol)[:-1] + simplify(pts[idx:], tol)
    return [pts[0], pts[-1]]


def path(geom, tol):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    out = []
    for poly in polys:
        for ring in poly[:1]:
            p = simplify([xy(*c[:2]) for c in ring], tol)
            if len(p) >= 3:
                out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in p) + "Z")
    return "".join(out)


def main():
    cw = {r["map_pcode"]: r for r in csv.DictReader(open(ROOT / "data/processed/crosswalk_nso_to_map.csv", encoding="utf-8")) if r["map_pcode"]}
    panel = {}
    f = lambda x, t=float: t(x) if x not in ("", None) else None
    for r in csv.DictReader(open(ROOT / "data/processed/soum_panel_with_weather_2012_2025.csv", encoding="utf-8")):
        panel.setdefault(r["code"], {})[r["year"]] = [
            f(r["total_mortality_pct"]), f(r["total_adult_losses"], int), f(r["total_head_start"], int),
            f(r["w_snow_anom_cm"]), f(r["w_temp_anom_c"]), f(r["s_prev_summer_rain_pct_normal"])]
    # Tsengel shape also covers Tsagaannuur (zero livestock), so its numbers are Tsengel's.
    soums = []
    for f in json.load(open(ROOT / "data/raw/boundaries/mng_admin2.geojson", encoding="utf-8"))["features"]:
        pc = f["properties"]["adm2_pcode"]
        c = cw.get(pc)
        soums.append({"d": path(f["geometry"], 0.6),
                      "n": f"{c['nso_name_en']} ({c['aimag_name_en']})" if c else f["properties"]["adm2_name"],
                      "v": panel.get(c["nso_code"], {}) if c else {}})
    aimags = [path(f["geometry"], 0.8) for f in
              json.load(open(ROOT / "data/raw/boundaries/mng_admin1.geojson", encoding="utf-8"))["features"]]
    w, h = xy(120.2, 41.4)
    html = TEMPLATE.replace("__W__", f"{w:.0f}").replace("__H__", f"{h:.0f}") \
        .replace("__SOUMS__", json.dumps(soums, ensure_ascii=False)) \
        .replace("__AIMAGS__", json.dumps(aimags))
    out = ROOT / "outputs/draft_map.html"
    out.write_text(html, encoding="utf-8")
    print(f"saved {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB), {len(soums)} soums")


TEMPLATE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>DRAFT - Dzud livestock losses by soum</title>
<style>
body{font-family:-apple-system,Helvetica,Arial,sans-serif;margin:24px;color:#222}
h1{font-size:20px;font-weight:600;margin:0 0 4px}p{margin:4px 0;color:#555;font-size:14px}
.ctl{display:flex;align-items:center;gap:12px;margin:14px 0}#yr{font-size:18px;font-weight:600;min-width:80px}
svg{width:100%;max-width:1100px;height:auto;background:#fafafa;border:1px solid #ddd}
path.s{stroke:#fff;stroke-width:.4}path.s:hover{stroke:#000;stroke-width:1.2}
path.a{fill:none;stroke:#333;stroke-width:.9;pointer-events:none}
.lg{display:flex;gap:10px;flex-wrap:wrap;font-size:13px;margin-top:8px}.lg span{display:inline-flex;align-items:center;gap:4px}
.lg i{width:14px;height:14px;display:inline-block;border:1px solid #ccc}
#tip{margin-top:8px;font-size:14px;min-height:20px}
</style></head><body>
<h1>Dzud by soum: livestock deaths and winter weather (DRAFT)</h1>
<p>Deaths: adult livestock losses / animals at start of year (NSO, CC BY 4.0). Weather: ERA5-Land monthly (Copernicus, CC BY 4.0), soum averages, compared with each soum's 1991-2020 normal. Boundaries: OCHA / NSO (HDX). Draft preview, not for citation.</p>
<div class="ctl"><select id="layer"><option value="0">Share of animals that died</option><option value="3">Snow depth vs normal (Nov-Mar)</option><option value="4">Temperature vs normal (Nov-Mar)</option><option value="5">Previous summer rain, % of normal</option></select>
<input id="s" type="range" min="2012" max="2025" step="1" value="2024" style="width:320px"><span id="yr"></span></div>
<svg viewBox="0 0 __W__ __H__" id="m"></svg>
<div class="lg" id="lg"></div><div id="tip">Hover over a soum.</div>
<script>
const S=__SOUMS__, A=__AIMAGS__;
const LAYERS={
 0:{b:[[2,'#fff5eb'],[6,'#fdd0a2'],[15,'#fd8d3c'],[30,'#d94801'],[1e9,'#7f2704']],l:['under 2%','2-6%','6-15%','15-30%','30% or more'],u:v=>v+'% died'},
 3:{b:[[-2,'#c6dbef'],[0,'#f7f7f7'],[3,'#d9d9f3'],[8,'#9e9ac8'],[1e9,'#54278f']],l:['less snow (< -2 cm)','-2 to 0 cm','0 to +3 cm','+3 to +8 cm','much more snow (> +8 cm)'],u:v=>(v>0?'+':'')+v+' cm snow vs normal'},
 4:{b:[[-2,'#2166ac'],[-0.5,'#92c5de'],[0.5,'#f7f7f7'],[2,'#f4a582'],[1e9,'#b2182b']],l:['much colder (< -2 C)','colder','near normal','warmer','much warmer (> +2 C)'],u:v=>(v>0?'+':'')+v+' C vs normal'},
 5:{b:[[60,'#8c510a'],[85,'#d8b365'],[115,'#f5f5f5'],[140,'#5ab4ac'],[1e9,'#01665e']],l:['very dry (< 60%)','dry','near normal','wet','very wet (> 140%)'],u:v=>v+'% of normal summer rain'}};
const m=document.getElementById('m'),ns='http://www.w3.org/2000/svg';
const ps=S.map(s=>{const p=document.createElementNS(ns,'path');p.setAttribute('d',s.d);p.setAttribute('class','s');m.appendChild(p);return p;});
A.forEach(d=>{const p=document.createElementNS(ns,'path');p.setAttribute('d',d);p.setAttribute('class','a');m.appendChild(p);});
const tip=document.getElementById('tip'),sl=document.getElementById('s'),ly=document.getElementById('layer');
function draw(){const y=sl.value,k=+ly.value,L=LAYERS[k];document.getElementById('yr').textContent=(y-1)+'/'+String(y).slice(2);
 document.getElementById('lg').innerHTML=L.b.map((b,i)=>`<span><i style="background:${b[1]}"></i>${L.l[i]}</span>`).join('')+'<span><i style="background:#ddd"></i>no data</span>';
 ps.forEach((p,i)=>{const v=S[i].v[y];const x=v?v[k]:null;p.style.fill=x==null?'#ddd':L.b.find(b=>x<b[0])[1];
  p.onmouseenter=()=>{if(!v){tip.textContent=S[i].n+': no data';return;}
   const d=v[0]!=null?`${v[0]}% died (${v[1].toLocaleString()} of ${v[2].toLocaleString()})`:'deaths: no data';
   tip.textContent=`${S[i].n}, winter ${y-1}/${String(y).slice(2)}: ${d} | snow ${v[3]>0?'+':''}${v[3]} cm vs normal | temp ${v[4]>0?'+':''}${v[4]} C vs normal | prev summer rain ${v[5]}% of normal`;};});}
ly.onchange=draw;
sl.oninput=draw;draw();
</script></body></html>"""

if __name__ == "__main__":
    main()
