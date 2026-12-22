"""site_herd.py - the 'herd that disappears' opening (D62).

Builds site/herd.html from the finished index page: the 3D ger opening is swapped for a unit chart in which
every dot is 100,000 adult animals (NSO national counts and adult losses, the same series as chapter 01).
Three dzuds play one after another as the reader scrolls; the animals that died move out of the herd into a
pile below, in blocks of 10 x 10 dots (one block = 10 million), so piles can be compared at a glance.

Design rules (from the research notes in DECISIONS D62):
  - no scroll hijacking: normal scrolling; each step plays a short animation when it is reached;
    a row of step buttons shows the length and jumps to a step; "Explore the data" on the first screen
  - same unit size in every step, so herds and piles are comparable across winters
  - deaths in the site's existing amber 'death' colours, the herd in a quiet neutral; no red
  - reduced-motion users get each step's final picture with no movement
  - every number comes from the build (no number typed here)
"""
import json
import re

UNIT = 100_000          # adult animals per dot


def herd_numbers(rows):
    """rows: national_series() of the build: year, winter, start (thousand), losses (thousand), pct."""
    by = {r["year"]: r for r in rows}
    first = rows[0]["winter"]
    s1_start = by[2000]["start"]                                 # count at end of 1999 = herd entering winter 1999/2000
    s1_loss = by[2000]["losses"] + by[2001]["losses"] + by[2002]["losses"]
    steps = [
        {"key": "1999", "start": s1_start, "loss": s1_loss, "pct": round(100 * s1_loss / s1_start)},
        {"key": "2010", "start": by[2010]["start"], "loss": by[2010]["losses"], "pct": by[2010]["pct"]},
        {"key": "2024", "start": by[2024]["start"], "loss": by[2024]["losses"], "pct": by[2024]["pct"]},
    ]
    worst = max(rows, key=lambda r: r["pct"])
    assert worst["year"] == 2010, "the text calls 2009/10 the worst winter; the data no longer say so"
    for s in steps:
        s["dots_start"] = round(s["start"] * 1000 / UNIT)
        s["dots_loss"] = round(s["loss"] * 1000 / UNIT)
        s["m_start"] = f'{s["start"] / 1000:.1f}'
        s["m_loss"] = f'{s["loss"] / 1000:.1f}'
    total = sum(s["loss"] for s in steps)
    import csv, pathlib                                           # latest national herd (NSO count at year end)
    root = pathlib.Path(__file__).resolve().parents[1]
    counts = {int(r["year"]): float(r["value_thousand_heads"]) for r in csv.DictReader(open(root / "data/interim/nso_livestock_count_soum_long.csv", encoding="utf-8"))
              if r["region_level"] == "national" and r["type_of_livestock"] == "Total"}
    ly = max(counts)
    assert total < counts[ly], "the sentence says the dead are less than today's herd"
    return {"steps": steps, "first_winter": first, "total_m": f"{total / 1000:.1f}",
            "total_dots": sum(s["dots_loss"] for s in steps),
            "now_year": ly, "now_m": f"{counts[ly] / 1000:.1f}", "now_dots": round(counts[ly] * 1000 / UNIT),
            "share_now": round(100 * total / counts[ly])}


def first_mn(w):            # "1970/71" -> "1970-1971"
    a = int(w[:4])
    return f"{a}-{a + 1}"


CSS = r"""
/* ---- opening (D69): one still screen, a two-second entrance; one dot = 100,000 adult animals ---- */
main{margin-top:0}
.herd{position:relative;min-height:calc(100vh - 56px);min-height:calc(100svh - 56px);display:flex;align-items:center;padding:40px 0 56px}
.hgrid{display:grid;grid-template-columns:minmax(0,.95fr) minmax(0,1.05fr);gap:64px;align-items:center;width:100%}
.hmast{margin:0 0 26px;padding-bottom:14px;border-bottom:1px solid var(--rule);font-size:14px;line-height:1.5;color:var(--slate);max-width:36em}
.hmast a{color:var(--blue)}
.hh1{margin:0 0 18px;font-weight:600;font-size:clamp(30px,3.3vw,44px);line-height:1.12;letter-spacing:-.018em;max-width:15em;color:var(--ink)}
.hbig{margin:0;font-weight:500;font-size:clamp(56px,7vw,104px);line-height:.92;letter-spacing:-.04em;color:var(--rust);font-variant-numeric:tabular-nums}
.hbig small{font-size:.38em;letter-spacing:-.01em;margin-left:.12em}
.hcap{margin:12px 0 0;font-size:19px;color:var(--ink);max-width:26em}
.hp{margin:0;font-size:18.5px;line-height:1.55;color:var(--slate);max-width:30em}
.hact{display:flex;flex-wrap:wrap;align-items:center;gap:14px 22px;margin-top:30px}
.hgo{display:inline-flex;align-items:center;background:var(--ink);color:var(--page);border-radius:4px;padding:11px 18px;font-size:15px;font-weight:500;text-decoration:none;transition:opacity .2s}
.hgo:hover{opacity:.88}
.hlink{font-size:15px;color:var(--ink);text-decoration:underline;text-decoration-color:var(--rule);text-underline-offset:4px}
.hlink:hover{text-decoration-color:var(--ink)}
.hfig{margin:0}
#herdcv{display:block;width:100%;height:min(58vh,520px)}
.hkey{margin-top:16px;max-width:30rem}
.hled{list-style:none;margin:0;padding:0;border-top:1px solid var(--rule)}
.hled li{border-bottom:1px solid var(--rule)}
.hled button{display:grid;grid-template-columns:14px 1fr auto;align-items:center;gap:10px;width:100%;border:0;background:transparent;color:var(--slate);
  padding:7px 4px;font-size:14px;text-align:left;border-radius:2px;transition:background .2s,color .2s}
.hled button b{font-weight:500;color:var(--ink);font-variant-numeric:tabular-nums}
.hled button:hover,.hled button:focus-visible,.hled button[aria-pressed=true]{background:rgba(127,140,160,.1);color:var(--ink)}
.hled i{width:9px;height:9px;border-radius:50%}
.k0{background:var(--slate)}.k1{background:var(--d2)}.k2{background:var(--d3)}.k3{background:var(--d4)}
.hunit{display:block;margin-top:10px;font-size:12.5px;line-height:1.5;color:var(--mute)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media (max-width:900px){
  .herd{min-height:0;padding:28px 0 40px}
  .hgrid{grid-template-columns:1fr;gap:22px}
  .hh1{margin-bottom:20px}.hcap{font-size:17px}.hp{font-size:16px}
  #herdcv{height:auto;aspect-ratio:1/1.02;max-height:62vh}
}
@media (prefers-reduced-motion:reduce){.hin{opacity:1;transform:none;transition:none}}
"""


def html(n, m):
    s1, s2, s3 = n["steps"]
    return f"""<section class="herd" id="top" aria-labelledby="h-title">
  <div class="wrap hgrid">
    <div class="htext">
      <p class="hmast" data-mn="Зудын эрсдэл бол Монгол орны малын хорогдол, цаг агаар, малын индексжүүлсэн даатгалын нээлттэй мэдээллийн сан. Хувилбар {m['version']}, өгөгдөл шинэчилсэн: {m['updated_mn']}. &lt;a href=&quot;#cite&quot;&gt;Иш татах&lt;/a&gt;">Pricing Dzud Risk is an open dataset of livestock losses, weather and index insurance in Mongolia. Version {m['version']}, data updated {m['updated']}. <a href="#cite">How to cite</a></p>
      <h1 class="hh1" id="h-title" data-mn="1999 оноос хойших гурван зудад Монгол орон {n['total_m']} сая том мал алдсан">In three dzuds since 1999, Mongolia lost {n['total_m']} million adult animals</h1>
      <p class="hp" data-mn="Энэ нь өнөөгийн малын тооны ({n['now_m']} сая, {n['now_year']} оны эцэс) талаас илүү юм. Энэхүү нээлттэй мэдээллийн сан сум бүрийн малын хорогдол, цаг агаар, даатгалын хамрагдалт, албан ёсны нөхөн төлбөрийн босгыг нэг дор цуглуулж, тоо бүрийг нийтэд нээлттэй эх хүснэгттэй нь холбосон.">That is more than half of the national herd today ({n['now_m']} million at the end of {n['now_year']}). This open dataset puts each soum's losses, weather, insurance uptake and official payout thresholds in one place, with every number traced to the public table it came from.</p>
      <div class="hact"><a class="hgo" href="#winters" data-mn="Үр дүнг унших">Read the findings</a><a class="hlink" href="#data" data-mn="Өгөгдлийг татах">Download the data</a></div>
    </div>
    <figure class="hfig">
      <p class="fig" data-mn="Зураг 1. Өнөөгийн мал сүрэг ба гурван зудад хорогдсон том мал">Figure 1. The herd today and the adult animals lost in three dzuds</p>
      <canvas id="herdcv" role="img" aria-label="Dot chart: Mongolia's herd today, {n['now_m']} million adult animals, above the {n['total_m']} million that died in three dzuds. Each dot is 100,000 animals."></canvas>
      <figcaption class="hkey">
        <ul class="hled">
          <li><button type="button" data-era="0" aria-pressed="false"><i class="k0"></i><span data-mn="Өнөөгийн мал сүрэг, {n['now_year']}">Herd today, {n['now_year']}</span><b>{n['now_m']}<span data-mn=" сая"> million</span></b></button></li>
          <li><button type="button" data-era="1" aria-pressed="false"><i class="k1"></i><span data-mn="Хорогдсон, 1999–2002">Died, 1999–2002</span><b>{s1['m_loss']}<span data-mn=" сая"> million</span></b></button></li>
          <li><button type="button" data-era="2" aria-pressed="false"><i class="k2"></i><span data-mn="Хорогдсон, 2009-2010">Died, 2009/10</span><b>{s2['m_loss']}<span data-mn=" сая"> million</span></b></button></li>
          <li><button type="button" data-era="3" aria-pressed="false"><i class="k3"></i><span data-mn="Хорогдсон, 2023-2024">Died, 2023/24</span><b>{s3['m_loss']}<span data-mn=" сая"> million</span></b></button></li>
        </ul>
        <span class="hunit" data-mn="Цэг бүр 100,000 том мал, дөрвөлжин бүр 10 сая. Эх сурвалж: Үндэсний статистикийн хороо, улсын малын тоо ба том малын хорогдол.">Each dot is 100,000 adult animals; each square, 10 million. Source: National Statistics Office of Mongolia, national livestock counts and adult losses.</span>
      </figcaption>
    </figure>
  </div>
</section>"""


JS = r"""
/* opening (D69): one still picture with a two-second entrance; hovering a winter in the key lights its dots */
const HERD=__HERDDATA__;
const REDUCE=matchMedia('(prefers-reduced-motion: reduce)').matches;
const hero=document.getElementById('top'),bar=document.querySelector('.bar'),hcv=document.getElementById('herdcv'),hc=hcv.getContext('2d');
const hD=HERD.steps.map(s=>s.dots_loss),hOFF=[0,hD[0],hD[0]+hD[1]],hTOT=hD[0]+hD[1]+hD[2],hNOW=HERD.now_dots;
const cl=x=>x<0?0:x>1?1:x,eOut=t=>1-Math.pow(1-t,3),eIO=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
const hCss=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function hRgb(h){h=h.replace('#','');if(h.length===3)h=h.split('').map(c=>c+c).join('');const v=parseInt(h,16);return[v>>16&255,v>>8&255,v&255];}
let hW=0,hHt=0,hDpr=1,hG=null,hPAL=null,hT0=0,hFocus=-1,hFoc=[1,1,1,1],hFocFrom=[1,1,1,1],hFocT=0,hQueued=false,lastLost=-1,STEP=0,hShown=-1;
function hGeom(){
  const r=hcv.getBoundingClientRect();hW=r.width;hHt=r.height;hDpr=Math.min(devicePixelRatio||1,2);
  hcv.width=Math.round(hW*hDpr);hcv.height=Math.round(hHt*hDpr);
  const LAB=hW<500?18:22,GAPV=hW<500?18:30,BPR=4;
  const s=Math.max(3,Math.min(hW/(BPR*10+(BPR-1)*1.2),(hHt-2*LAB-GAPV)/(30+2*1.2)));
  const gap=1.2*s,bw=10*s,blockW=bw+gap,GW=BPR*bw+(BPR-1)*gap,GH=2*LAB+GAPV+30*s+2*gap;
  const x0=(hW-GW)/2,y0=Math.max(0,(hHt-GH)/2),herdY=y0+LAB,pileY=herdY+20*s+gap+GAPV+LAB;
  const pos=(i,top)=>{const b=Math.floor(i/100),k=i%100;return{x:x0+(b%BPR)*blockW+(k%10)*s+s/2,y:top+Math.floor(b/BPR)*(bw+gap)+Math.floor(k/10)*s+s/2};};
  hG={s,r:s*.34,x0,herdY,pileY,herd:i=>pos(i,herdY),pile:i=>pos(i,pileY),fs:hW<500?11.5:13};
}
function hDraw(now){
  hQueued=false;if(!hG)hGeom();if(!hPAL)hPAL={alive:hRgb(hCss('--slate')),era:[null,hRgb(hCss('--d2')),hRgb(hCss('--d3')),hRgb(hCss('--d4'))],label:hCss('--mute')};
  const t=REDUCE?1e9:now-hT0;let more=false;
  hc.setTransform(hDpr,0,0,hDpr,0,0);hc.clearRect(0,0,hW,hHt);
  // focus (hovering a winter in the key) eases in over 250 ms
  const fu=REDUCE?1:eIO(cl((now-hFocT)/250));if(fu<1)more=true;
  const foc=hFoc.map((v,i)=>hFocFrom[i]+(v-hFocFrom[i])*fu);
  const lab=cl((t-150)/600);hc.globalAlpha=lab;hc.font=`400 ${hG.fs}px "Commissioner",system-ui,sans-serif`;hc.fillStyle=hPAL.label;
  hc.fillText(T(`Herd today, ${HERD.now_year}`,`Өнөөгийн мал сүрэг, ${HERD.now_year}`),hG.x0,hG.herdY-8);
  hc.fillText(T('Died in three dzuds','Гурван зудад хорогдсон'),hG.x0,hG.pileY-8);
  // herd: a soft diagonal wave in (0-0.9 s)
  const A=hPAL.alive;hc.fillStyle=`rgb(${A.join(',')})`;
  const done=[];
  for(let i=0;i<hNOW;i++){
    const q=hG.herd(i),b=Math.floor(i/100),k=i%100,d=((b%4)*10+(k%10)+Math.floor(b/4)*10+Math.floor(k/10))/60;
    const v=eOut(cl((t-d*600)/450));if(v<1)more=true;if(v<=0)continue;
    if(v>=1&&foc[0]===1){done.push(q);continue;}
    hc.globalAlpha=v*foc[0];hc.beginPath();hc.arc(q.x,q.y-(1-v)*hG.s,hG.r,0,6.2832);hc.fill();
  }
  hc.globalAlpha=1;hc.beginPath();for(const q of done){hc.moveTo(q.x+hG.r,q.y);hc.arc(q.x,q.y,hG.r,0,6.2832);}hc.fill();
  // pile: each winter's dead drop in after the one before (0.7-2.1 s); the number counts what has landed
  let landed=0;
  for(let e=1;e<=3;e++){
    const B=hPAL.era[e];hc.fillStyle=`rgb(${B.join(',')})`;
    for(let j=0;j<hD[e-1];j++){
      const q=hOFF[e-1]+j,p=hG.pile(q),start=420+(e-1)*400+(j/hD[e-1])*360,v=eOut(cl((t-start)/420));
      if(v<1)more=true;if(v<=0)continue;if(v>=1)landed++;
      hc.globalAlpha=v*foc[e];hc.beginPath();hc.arc(p.x,p.y-(1-v)*hG.s*2.2,hG.r*(1+.4*(1-v)),0,6.2832);hc.fill();
    }
  }
  hc.globalAlpha=1;
  if(more&&!REDUCE)hQ();
}
function hQ(){if(!hQueued){hQueued=true;requestAnimationFrame(hDraw);}}
function hFocus_(e){hFocFrom=hFoc.slice();hFoc=[0,1,2,3].map(i=>e<0||i===e?1:.16);hFocT=performance.now();hQ();
  document.querySelectorAll('.hled button').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.era===e)));}
document.querySelectorAll('.hled button').forEach(b=>{const e=+b.dataset.era;
  b.addEventListener('pointerenter',()=>hFocus_(e));b.addEventListener('pointerleave',()=>hFocus_(-1));
  b.addEventListener('focus',()=>hFocus_(e));b.addEventListener('blur',()=>hFocus_(-1));
  b.addEventListener('click',()=>hFocus_(b.getAttribute('aria-pressed')==='true'?-1:e));});
function onScroll(){if(lastLost===-1){lastLost=0;hQ();}}
new ResizeObserver(()=>{hG=null;hQ();}).observe(hcv);
new MutationObserver(()=>{hPAL=null;hQ();}).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
/* start the entrance once fonts are ready (so the labels do not jump); the text rises in with it */
const hGo=()=>{hT0=performance.now();hQ();};
if(document.fonts&&!REDUCE)document.fonts.ready.then(()=>requestAnimationFrame(hGo));else hGo();
"""


def apply(page, rows, meta):
    n = herd_numbers(rows)
    out = page
    out = out.replace('<div class="bar dark">', '<div class="bar">', 1)
    out, k = re.subn(r'<section class="hero" id="top".*?</section>', lambda _: html(n, meta), out, count=1, flags=re.S)
    assert k == 1, "hero section not found"
    out = out.replace('<canvas id="snow" aria-hidden="true"></canvas>', '', 1)
    a = out.index("/* opening: scroll drives the story */")
    b = out.index("addEventListener('scroll',onScroll,{passive:true});addEventListener('resize',onScroll);")
    b += len("addEventListener('scroll',onScroll,{passive:true});addEventListener('resize',onScroll);")
    data = n
    out = out[:a] + JS.replace("__HERDDATA__", json.dumps(data, ensure_ascii=False)) + out[b:]
    a = out.index("/* foreground snow:")
    b = out.index("/* English / Mongolian */")
    out = out[:a] + out[b:]
    out, k = re.subn(r'<script type="module">\s*import \{startGer\}.*?</script>\s*', "", out, count=1, flags=re.S)
    assert k == 1, "3D module script not found"
    i = out.index("</style>")
    out = out[:i] + CSS + out[i:]
    for gone in ("startGer", 'id="snow"', "gerApi", "three.module"):
        assert gone not in out, gone
    return out, n
