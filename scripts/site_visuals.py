"""D78/D80: notebook layer (D80 replaced D78's soft rounded cards with drawn outlines, squared paper and handwritten notes) on top of the bulletin design (D70).

Called by 11_build_site.py after site_pages.apply():
  - small hand-drawn style illustrations for "how a dzud builds" and "how insurance pays"
  - "In short": four plain-language tiles right after the map, each linking to its part of the page
  - rounded panels with soft depth for the interactive tools (map, calculator, soum profile, threshold map)
  - pill-shaped controls
Numbers in the summary are read from the built page, so they always match the sections they link to.
"""
import pathlib
import re


def sheep(x, y, s=1.0, thin=False, cls="sh"):
    rx, ry = (10.5 if thin else 13) * s, 8 * s
    bumps = "".join(f'<circle cx="{x + dx * s:.1f}" cy="{y - 6 * s:.1f}" r="{4.2 * s:.1f}"/>' for dx in (-7, 0, 7)) if not thin else ""
    legs = "".join(f'<line x1="{x + dx * s:.1f}" y1="{y + 5 * s:.1f}" x2="{x + dx * s:.1f}" y2="{y + 13 * s:.1f}"/>' for dx in (-8, -3, 3, 8))
    return (f'<g class="{cls}"><g class="legs">{legs}</g><g class="wool"><ellipse cx="{x}" cy="{y}" rx="{rx:.1f}" ry="{ry:.1f}"/>{bumps}</g>'
            f'<ellipse class="head" cx="{x + rx + 2 * s:.1f}" cy="{y - 4 * s:.1f}" rx="{4.6 * s:.1f}" ry="{3.6 * s:.1f}"/></g>')


def svg(body, label):
    return f'<svg class="ill" viewBox="0 0 160 90" role="img" aria-label="{label}">{body}</svg>'


DRY = svg(
    '<rect class="sky" width="160" height="90"/>'
    '<circle class="sun" cx="128" cy="24" r="12"/>'
    '<g class="rays">' + "".join(f'<line x1="{128 + 17 * c:.1f}" y1="{24 + 17 * s:.1f}" x2="{128 + 22 * c:.1f}" y2="{24 + 22 * s:.1f}"/>'
                                for c, s in ((1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7))) + '</g>'
    '<path class="dry" d="M0 66 Q40 60 80 64 T160 62 V90 H0Z"/>'
    '<g class="crack"><polyline points="20,74 28,79 26,85"/><polyline points="104,72 112,78 120,76"/><polyline points="60,80 68,84"/></g>'
    '<g class="tuft"><path d="M36 66 l-2 -6 M38 66 l1 -7 M40 66 l3 -5"/><path d="M132 64 l-2 -5 M134 64 l1 -6"/></g>'
    + sheep(72, 52, 1, thin=True), "A dry summer: little grass, a thin sheep")

WINTER = svg(
    '<rect class="skyw" width="160" height="90"/>'
    '<g class="flake">' + "".join(f'<circle cx="{x}" cy="{y}" r="1.6"/>' for x, y in ((14, 14), (40, 26), (66, 10), (92, 22), (118, 12), (146, 28), (26, 40), (136, 44), (58, 36))) + '</g>'
    '<g class="ger"><path d="M100 60 Q118 38 136 60Z"/><rect x="102" y="59" width="32" height="14"/><rect class="door" x="115" y="63" width="6" height="10"/></g>'
    + sheep(48, 58, 1)
    + '<path class="snow" d="M0 66 Q30 60 60 66 T120 68 T160 64 V90 H0Z"/>', "A hard winter: deep snow over the pasture")

SPRING = svg(
    '<rect class="sky" width="160" height="90"/>'
    '<path class="grass" d="M0 64 Q50 58 100 63 T160 60 V90 H0Z"/>'
    '<path class="patch" d="M8 74 q14 -6 30 0 q-10 6 -30 0Z M112 78 q16 -6 34 0 q-14 6 -34 0Z"/>'
    + sheep(62, 52, 1) + sheep(96, 60, .62, cls="sh lamb"), "Spring: a ewe with her lamb")

DIE = svg(
    '<rect class="skyw" width="160" height="90"/>'
    '<g class="flake">' + "".join(f'<circle cx="{x}" cy="{y}" r="1.5"/>' for x, y in ((20, 16), (54, 10), (88, 20), (126, 12), (150, 30), (36, 34))) + '</g>'
    + sheep(56, 56, .9, cls="sh dim") + sheep(98, 60, .9, cls="sh dim")
    + '<path class="snow" d="M0 68 Q40 62 80 68 T160 66 V90 H0Z"/>', "Winter and spring losses")

COUNT = svg(
    '<rect class="sky" width="160" height="90"/>'
    '<rect class="board" x="56" y="14" width="48" height="64" rx="5"/><rect class="clip" x="70" y="10" width="20" height="9" rx="3"/>'
    '<g class="tally"><path d="M64 34 v12 M69 34 v12 M74 34 v12 M79 34 v12 M61 44 l22 -8"/><path d="M88 34 v12 M93 34 v12"/>'
    '<path d="M64 56 h32 M64 64 h24"/></g>', "A count of the herd")

THRESH = svg(
    '<rect class="sky" width="160" height="90"/>'
    '<rect class="bar" x="34" y="58" width="16" height="20" rx="2"/><rect class="bar" x="58" y="48" width="16" height="30" rx="2"/>'
    '<rect class="bar hit" x="82" y="24" width="16" height="54" rx="2"/><rect class="bar" x="106" y="54" width="16" height="24" rx="2"/>'
    '<line class="tline" x1="26" y1="44" x2="132" y2="44"/><line class="base" x1="26" y1="78" x2="132" y2="78"/>', "Which soums passed the threshold")

PAID = svg(
    '<rect class="sky" width="160" height="90"/>'
    '<rect class="note" x="40" y="30" width="62" height="34" rx="5"/><text class="cur" x="71" y="53" text-anchor="middle">₮</text>'
    '<circle class="coin" cx="112" cy="58" r="12"/><circle class="coin2" cx="112" cy="58" r="7"/>', "The payout")

ILL_CSS = '''
/* D78: illustrations */
.ill{display:block;width:100%;height:auto;border-radius:12px}
.ill .sky{fill:#eef2f5}.ill .skyw{fill:#e7edf3}
.ill .sun{fill:#e6b459}.ill .rays line{stroke:#e6b459;stroke-width:2;stroke-linecap:round}
.ill .dry{fill:#dcc9a1}.ill .crack polyline{fill:none;stroke:#b39b6c;stroke-width:1.3;stroke-linecap:round}
.ill .tuft path{stroke:#a78f5c;stroke-width:1.6;stroke-linecap:round;fill:none}
.ill .grass{fill:#cfe0b5}.ill .patch{fill:#fff}
.ill .snow{fill:#fff;stroke:#d5dee7;stroke-width:1}.ill .flake circle{fill:#fff}
.ill .ger path,.ill .ger rect{fill:#fff;stroke:#3b4654;stroke-width:1.4}.ill .ger .door{fill:#a3441a;stroke:none}
.ill .sh .wool ellipse,.ill .sh .wool circle{fill:#fff;stroke:#3b4654;stroke-width:1.4}
.ill .sh .head{fill:#3b4654}.ill .sh .legs line{stroke:#3b4654;stroke-width:1.6;stroke-linecap:round}
.ill .sh.dim{opacity:.55}
.ill .board{fill:#fff;stroke:#3b4654;stroke-width:1.4}.ill .clip{fill:#3b4654}
.ill .tally path{stroke:#3b4654;stroke-width:1.8;stroke-linecap:round;fill:none}
.ill .bar{fill:#b9c6d3}.ill .bar.hit{fill:#a3441a}.ill .tline{stroke:#17202b;stroke-width:1.6;stroke-dasharray:4 3}.ill .base{stroke:#9aa6b2;stroke-width:1.2}
.ill .note{fill:#dce9d6;stroke:#3b4654;stroke-width:1.4}.ill .cur{font:600 20px Commissioner,sans-serif;fill:#3b4654}
.ill .coin{fill:#e6b459;stroke:#3b4654;stroke-width:1.4}.ill .coin2{fill:none;stroke:#3b4654;stroke-width:1}
html:not([data-theme=light]) .ill .sky{fill:#1c2a40}html:not([data-theme=light]) .ill .skyw{fill:#1a2a42}
html:not([data-theme=light]) .ill .dry{fill:#6b5d43}html:not([data-theme=light]) .ill .grass{fill:#40553a}
html:not([data-theme=light]) .ill .snow,html:not([data-theme=light]) .ill .patch{fill:#dfe6ee}
'''

TILE_CSS = '''
/* D78: rounded, tactile layer */
:root{--card:#f3f6f8;--lift:0 1px 2px rgba(20,30,45,.05),0 12px 32px rgba(20,30,45,.08);--r:20px}
html:not([data-theme=light]){--card:#18263c;--lift:0 1px 2px rgba(0,0,0,.3),0 12px 32px rgba(0,0,0,.35)}
/* illustrated steps (how a dzud builds, how insurance pays) */
.steps.il,.flow.il{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;max-width:none;margin:18px 0 26px}
.flow.il{grid-template-columns:repeat(4,minmax(0,1fr))}
.steps.il li,.flow.il li{display:flex!important;flex-direction:column;gap:6px;background:var(--card);border:0!important;border-radius:var(--r);padding:12px 12px 20px!important;margin:0}
.steps.il li .ill,.flow.il li .ill{margin-bottom:10px}
.steps.il li>span,.steps.il li>b,.steps.il li>p,.flow.il li>span,.flow.il li>b,.flow.il li>p{padding:0 8px}
.steps.il b,.flow.il b{font-size:19px!important}
/* panels with depth for the tools */
.mapcard{background:var(--paper)!important;border:1px solid var(--rule)!important;border-radius:24px!important;box-shadow:var(--lift)!important;padding:22px 26px 18px!important}
.calc{margin-top:46px!important;background:var(--card)!important;border:0!important;border-radius:var(--r)!important;padding:28px 32px!important;max-width:none!important}
#sout{background:var(--paper);border:1px solid var(--rule);border-radius:24px;box-shadow:var(--lift);padding:30px 34px}
.th26{background:var(--card)!important;border-radius:var(--r)!important;padding:22px 26px!important}
.pair figure{background:var(--card)!important;border-radius:var(--r)!important;padding:18px 20px!important;margin:0!important}
.waffle{border-radius:12px}
/* controls */
.finder input{border:1px solid var(--rule);border-radius:16px;box-shadow:var(--lift);padding:16px 20px}
#sres{border-radius:16px;overflow:hidden}
.tabs{gap:6px;border-bottom:0!important}
.tabs .tab{border-radius:999px!important;padding:8px 16px!important;border:1px solid var(--rule)!important;text-decoration:none!important;background:transparent}
.tabs .tab::after{display:none!important}
.tabs .tab[aria-selected=true]{background:var(--ink)!important;color:var(--page)!important;border-color:var(--ink)!important}
.tabs .tab:hover{border-color:var(--slate)!important}
.chip,.playbtn,.switch button,.thr button{border-radius:999px!important}
.mapcard .chips{gap:0!important;flex-wrap:nowrap!important;overflow-x:auto;scrollbar-width:none}.mapcard .chips::-webkit-scrollbar{display:none}.mapcard .chip{padding:6px 7px!important;flex:none}
.hgo{border-radius:999px}
details>summary{border-radius:999px}
.morebox{margin-top:30px}
.morebox>summary{display:inline-block;padding:10px 18px;background:var(--card);color:var(--ink);font-weight:500}
/* "In short" */
#short.panel{padding-top:72px}
.short{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.short li{margin:0}
.short a{display:flex;flex-direction:column;height:100%;box-sizing:border-box;background:var(--card);border-radius:var(--r);padding:22px 22px 20px;text-decoration:none;color:var(--slate);transition:transform .2s,box-shadow .2s}
.short a:hover{transform:translateY(-2px);box-shadow:var(--lift)}
.short a:focus-visible{outline:2px solid var(--blue);outline-offset:3px}
.short b{font-size:34px;font-weight:600;letter-spacing:-.02em;color:var(--ink);line-height:1.1;margin-bottom:10px;font-variant-numeric:tabular-nums}
.short b.r{color:var(--rust)}.short b.bl{color:var(--blue)}
.short span{font-size:16px;line-height:1.5;flex:1}
.short em{font-style:normal;margin-top:16px;font-size:14.5px;color:var(--blue);font-weight:500}
@media (prefers-reduced-motion:reduce){.short a{transition:none}.short a:hover{transform:none}}
@media (max-width:900px){.short{grid-template-columns:1fr 1fr}.flow.il{grid-template-columns:1fr 1fr}}
@media (max-width:640px){.short,.steps.il,.flow.il{grid-template-columns:1fr}.mapcard,#sout{padding:16px;border-radius:18px}}
'''


CTL_CSS = r'''/* D79: simpler opening - one dropdown and one winter slider */
#map .tabs{display:none!important}
#map .chips .chip{display:none!important}
.mapcard .chips{flex-wrap:nowrap!important;gap:16px!important;align-items:center;border-bottom:0!important;border-top:1px solid var(--rule);padding:16px 0 6px!important;margin:6px 0 10px!important;overflow:visible!important}
.mapcard .chips .yl{font-size:14px;color:var(--mute);font-variant-numeric:tabular-nums;flex:none}
#yrange{flex:1;min-width:120px;accent-color:var(--ink);height:28px;cursor:pointer}
.maphead{align-items:center!important}
.maphead .yr{flex:1}
.layerlab{display:flex;align-items:center;gap:10px;font-size:15px;color:var(--slate)}
#layersel{font:inherit;font-size:15.5px;color:var(--ink);background:var(--card);border:1px solid var(--rule);border-radius:999px;padding:9px 38px 9px 16px;appearance:none;-webkit-appearance:none;cursor:pointer;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%2369737e' stroke-width='1.5'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 15px center;background-size:10px}
#layersel:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.maphead .nat{flex-basis:100%;order:3}
#map .fig.after{margin:14px 0 0;font-weight:400;color:var(--mute);font-size:14px}
@media (max-width:640px){.layerlab span{display:none}.maphead .yr{font-size:24px!important}.mapcard .chips{gap:8px!important}.mapcard .chips .yl{font-size:12.5px}#play span{display:none}#play{padding:8px 11px!important}#yrange{min-width:0}}
'''

CTL_JS = r'''<script>
/* D79: one "Show" dropdown instead of seven buttons, one slider instead of fourteen winter buttons */
(()=>{const card=document.getElementById('mappanel');if(!card)return;
 const chips=document.getElementById('chips'),box=card.querySelector('.mapbox'),head=card.querySelector('.maphead');
 const fig=document.querySelector('#map .fig');if(fig){card.after(fig);fig.classList.add('after');}
 box.after(chips);
 const cs=[...chips.querySelectorAll('.chip')],ys=cs.map(b=>+b.dataset.y);
 const w=y=>LANG==='mn'?(y-1)+'-'+y:(y-1)+'/'+String(y).slice(2);
 const a=document.createElement('span'),b=document.createElement('span');a.className=b.className='yl';
 const r=document.createElement('input');r.type='range';r.id='yrange';r.min=0;r.max=ys.length-1;r.step=1;
 chips.append(a,r,b);
 const lab=()=>{a.textContent=w(ys[0]);b.textContent=w(ys[ys.length-1]);r.setAttribute('aria-label',T('Winter','Өвөл'));r.setAttribute('aria-valuetext',w(ys[+r.value]));};
 r.addEventListener('input',()=>{cs[+r.value].click();lab();});
 const sync=()=>{const i=cs.findIndex(c=>c.getAttribute('aria-pressed')==='true');if(i>=0)r.value=i;lab();};
 new MutationObserver(sync).observe(chips,{subtree:true,attributes:true,attributeFilter:['aria-pressed']});
 const tabs=[...document.querySelectorAll('#map .tabs .tab')];
 const l=document.createElement('label');l.className='layerlab';l.innerHTML='<span data-mn="Харуулах">Show</span>';
 const s=document.createElement('select');s.id='layersel';
 tabs.forEach((t,i)=>{const o=document.createElement('option');o.value=i;o.dataset.en=t.dataset.en||t.textContent;o.dataset.mn=t.dataset.mn;o.textContent=t.textContent;if(t.getAttribute('aria-selected')==='true')o.selected=true;s.append(o);});
 s.addEventListener('change',()=>tabs[+s.value].click());
 l.append(s);head.insertBefore(l,head.querySelector('.nat'));
 if(LANG==='mn')l.querySelector('span').textContent='Харуулах';
 const _sl=setLang;setLang=function(x){_sl(x);lab();};
 sync();})();
</script>
'''


NB_CSS = r'''/* D80: notebook theme - squared paper, drawn outlines, blue-pen notes (replaces the soft rounded cards of D78) */
:root{--pen:#1f58a3;--gridline:rgba(29,79,145,.09);--hl:rgba(240,190,80,.55);--outline:#17202b}
html:not([data-theme=light]){--pen:#a9c1ff;--gridline:rgba(160,190,255,.07);--hl:rgba(240,190,80,.28);--outline:#c9d3df}
#map.mapopen{background-color:var(--page);background-image:linear-gradient(var(--gridline) 1px,transparent 1px),linear-gradient(90deg,var(--gridline) 1px,transparent 1px);background-size:22px 22px}
.mapcard,#sout,.short a,.steps.il li,.flow.il li,.calc,.th26,.pair figure{border-radius:3px!important;box-shadow:none!important;border:1.5px solid var(--outline)!important;background:var(--paper)!important}
.finder input{border-radius:3px!important;box-shadow:none!important;border:1.5px solid var(--outline)!important}
#sres{border-radius:3px!important;border:1.5px solid var(--outline)!important;box-shadow:none!important}
#layersel,#play,.chip,.switch button,.thr button,.tabs .tab,.hgo,details>summary,.morebox>summary{border-radius:3px!important}
#layersel{background-color:var(--paper)!important;border:1.5px solid var(--outline)!important}
.morebox>summary{border:1.5px solid var(--outline);background:transparent!important}
.short a:hover{transform:none!important;box-shadow:none!important;background:var(--page)!important}
.short b{display:inline;align-self:flex-start;background:linear-gradient(transparent 58%,var(--hl) 58%,var(--hl) 90%,transparent 90%);padding:0 .22em;margin:0 -.22em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.ill{border-radius:2px!important}
/* handwritten notes */
.hand{position:absolute;font-family:Caveat,'Comic Sans MS',cursive;font-weight:400;font-size:26px;line-height:1.05;color:var(--pen);pointer-events:none;z-index:5;max-width:15em}
.hand.sm{font-size:23px}
.hand-arrow{position:absolute;left:0;top:0;pointer-events:none;overflow:visible;z-index:5}
.hand-arrow path{fill:none;stroke:var(--pen);stroke-width:2.3;stroke-linecap:round;stroke-linejoin:round}
.finder,.calc,.thside{position:relative}
.hfind{left:2px;top:-38px;white-space:nowrap}
.hcalc{left:230px;top:-36px;white-space:nowrap;transform:rotate(-2deg)}
.hthr{position:static;display:block;margin-top:18px;transform:rotate(-1.5deg)}
@media (max-width:760px){.hmap,.hand-arrow{display:none}.hfind{top:-32px}.mapintro .finder{margin-top:30px!important}.hcalc{top:-32px;left:10px;transform:rotate(-1deg)}}
'''

POLISH_CSS = r'''/* D85: polish pass - fewer rules, nothing scrolls sideways, buttons on one line */
html,body{overflow-x:clip}
button,.chip,.tab,#layersel,.hgo{white-space:nowrap}
section.panel{border-top:0!important}
.stats,.stats .stat{border-top:0!important;border-bottom:0!important}
.hled li,.thkey li,dl.terms dd{border-bottom:0!important}
input[type=range]{color:var(--mute)}
@media (max-width:400px){.switch button{padding-left:10px!important;padding-right:10px!important}}
/* D86: "not vibe-coded" pass */
/* the winter heading never breaks word by word; the menu moves to the next line instead */
.maphead .yr{flex:1 0 auto!important;white-space:nowrap}
/* the dzud year and the insurance steps: sketches with captions, not a grid of identical boxes */
.steps.il li,.flow.il li{border:0!important;background:transparent!important;padding:0!important}
.steps.il li>span,.steps.il li>b,.steps.il li>p,.flow.il li>span,.flow.il li>b,.flow.il li>p{padding:0!important}
.steps.il .ill,.flow.il .ill{border:1.5px solid var(--outline);border-radius:3px!important}
@media (max-width:640px){
 .steps.il,.flow.il{grid-template-columns:1fr!important;gap:22px!important}
 .steps.il li,.flow.il li{display:grid!important;grid-template-columns:116px 1fr;column-gap:16px;row-gap:2px;align-items:start}
 .steps.il li .ill,.flow.il li .ill{grid-row:1 / span 3;margin:0!important}
}
/* uneven rhythm: sections that continue the one before sit closer to it */
#short.panel{padding-top:48px!important}
#two.panel,#record.panel,#early.panel{padding-top:64px!important}
/* 44 px touch targets on phones, without changing how the controls look */
@media (pointer:coarse){
 #lang-en,#lang-mn,#theme,#play,.switch button,.thr button{position:relative}
 #lang-en::after,#lang-mn::after,#theme::after,#play::after,.switch button::after,.thr button::after{content:"";position:absolute;left:0;right:0;top:-8px;bottom:-8px}
 details>summary{min-height:44px}
 .hled button{min-height:44px}
 input[type=range]{height:44px}
 .cat a{display:inline-block;padding:11px 0;margin:-11px 0}
}
'''

NB_JS = r'''<script>
/* D80: handwritten notes. Few, and tied to the data: the map note always names the hardest-hit soum of the winter on screen. */
(()=>{const mk=(cls,en,mn,parent)=>{const d=document.createElement('div');d.className='hand '+cls;d.dataset.hen=en;d.dataset.hmn=mn;parent.appendChild(d);return d;};
 const notes=[];
 const f=document.querySelector('.finder');if(f)notes.push(mk('sm hfind','start with your own soum','өөрийн сумаас эхлээрэй',f));
 const c=document.querySelector('.calc');if(c)notes.push(mk('sm hcalc','try moving the slider','гулсуурыг хөдөлгөөд үз',c));
 const th=document.querySelector('.thside');if(th)notes.push(mk('sm hthr','darker blue: the family carries more of the loss itself','бараан өнгө тусам малчин хохирлоо өөрөө илүү даана',th));
 const words=()=>notes.forEach(n=>n.textContent=LANG==='mn'?n.dataset.hmn:n.dataset.hen);
 // map note
 const box=document.querySelector('.mapbox'),svgM=document.getElementById('m');if(!box||!svgM){words();return;}
 box.style.position='relative';
 const note=document.createElement('div');note.className='hand hmap';box.appendChild(note);
 const ns='http://www.w3.org/2000/svg',ar=document.createElementNS(ns,'svg');ar.setAttribute('class','hand-arrow');box.appendChild(ar);
 function mapNote(){
  if(typeof LAYER==='undefined'||LAYER!==0||(typeof DOTS!=='undefined'&&DOTS)||innerWidth<760){note.style.display='none';ar.innerHTML='';return;}
  let best=-1,bv=-1;S.forEach((s,i)=>{if(!s.c||s.c.charAt(0)==='5')return;const v=s.v[YEAR];if(v&&v[0]!=null&&v[2]>=5000&&v[0]>bv){bv=v[0];best=i;}});
  if(best<0){note.style.display='none';ar.innerHTML='';return;}
  const s=S[best],p=document.querySelector('#soums path.s[data-i="'+best+'"]');if(!p)return;
  const pct=Math.round(bv);
  note.textContent=LANG==='mn'?(s.nm+' сум малынхаа '+pct+'%-ийг алдсан нь тэр өвлийн хамгийн их'):(s.ne+' lost '+pct+'% of its animals, the most of any soum that winter');
  note.style.display='block';
  const ob=box.getBoundingClientRect(),bb=p.getBoundingClientRect();
  const x=bb.left-ob.left+bb.width/2,y=bb.top-ob.top+bb.height/2,right=x>ob.width/2;
  note.style.left=right?'':'0px';note.style.right=right?'0px':'';note.style.top='-4px';note.style.textAlign=right?'right':'left';
  const nb=note.getBoundingClientRect();const sx=(right?nb.left+nb.width*0.35:nb.left+nb.width*0.65)-ob.left,sy=nb.bottom-ob.top+6;
  const cx=(sx+x)/2+(right?50:-50),cy=(sy+y)/2-10,ex=x,ey=y-4;
  const ang=Math.atan2(ey-cy,ex-cx),L=12;
  ar.setAttribute('width',ob.width);ar.setAttribute('height',ob.height);
  ar.innerHTML='<path d="M'+sx.toFixed(1)+' '+sy.toFixed(1)+' Q'+cx.toFixed(1)+' '+cy.toFixed(1)+' '+ex.toFixed(1)+' '+ey.toFixed(1)+
   ' M'+ex.toFixed(1)+' '+ey.toFixed(1)+' l'+(L*Math.cos(ang+2.6)).toFixed(1)+' '+(L*Math.sin(ang+2.6)).toFixed(1)+
   ' M'+ex.toFixed(1)+' '+ey.toFixed(1)+' l'+(L*Math.cos(ang-2.6)).toFixed(1)+' '+(L*Math.sin(ang-2.6)).toFixed(1)+'"/>';}
 const yr=document.getElementById('yr');if(yr)new MutationObserver(()=>requestAnimationFrame(mapNote)).observe(yr,{childList:true,characterData:true,subtree:true});
 document.querySelectorAll('#map .tabs .tab').forEach(t=>new MutationObserver(()=>requestAnimationFrame(mapNote)).observe(t,{attributes:true,attributeFilter:['aria-selected']}));
 addEventListener('resize',()=>requestAnimationFrame(mapNote));
 const _sl=setLang;setLang=function(x){_sl(x);words();mapNote();};
 words();if(document.fonts&&document.fonts.ready)document.fonts.ready.then(mapNote);mapNote();})();
</script>
'''


def num(page, pat, what):
    m = re.search(pat, page, flags=re.S)
    assert m, what
    return m.group(1)


def apply(page):
    # illustrations into the steps and the insurance flow, one per item, in order
    def fill(page, cls, ills):
        a = page.index(f'<ol class="{cls} il">')
        b = page.index("</ol>", a)
        block = page[a:b]
        parts = block.split("<li>")
        assert len(parts) - 1 == len(ills), (cls, len(parts) - 1)
        block = parts[0] + "".join("<li>" + ill + p for ill, p in zip(ills, parts[1:]))
        return page[:a] + block + page[b:]
    page = fill(page, "steps", [DRY, WINTER, SPRING])
    page = fill(page, "flow", [DIE, COUNT, THRESH, PAID])
    # "In short", with numbers taken from the sections it points to
    lost = num(page, r'Mongolia lost ([\d.]+) million adult animals', "herd total")
    none = num(page, r'Where the 2023/24 dzud hit hardest, (\d+)% of herder families had no insurance', "uninsured")
    more = num(page, r'insurance would have paid out ([\d,]+) more times', "2026 change")
    jan = num(page, r'1 January</span>.*?<b>(\d+)%</b>', "early warning")
    short = f'''<section class="panel" id="short"><div class="wrap">
  <h2 class="statement" data-mn="Товчхондоо">In short</h2>
  <ul class="short">
    <li><a href="#top"><b class="r">{lost} <small data-mn="сая">million</small></b><span data-mn="1999 оноос хойших гурван зудад хорогдсон том мал. Ихэнх нь өвөл, хавар хорогддог.">adult animals died in three dzuds since 1999, most of them in winter and spring.</span><em data-mn="Зуд хэр их хохирол учруулдаг вэ">How big dzuds are</em></a></li>
    <li><a href="#insurance"><b>{none}%</b><span data-mn="2023-2024 оны зуд хамгийн хүнд туссан сумдын малчин өрх даатгалгүй байв. Нөхөн төлбөр одоог хүртэл 9, 10 дугаар сард л ирж байсан.">of herder families had no insurance in the soums hit hardest in 2023/24. So far, payouts have come only in September or October.</span><em data-mn="Даатгал хэрхэн ажилладаг вэ">How insurance works</em></a></li>
    <li><a href="#thresholds"><b class="bl">+{more}</b><span data-mn="2026 оны шинэ босгоор тооцвол өнгөрсөн өвлүүдэд нэмж олгох байсан нөхөн төлбөр.">more payouts in past winters if the new 2026 thresholds had applied.</span><em data-mn="2026 оны өөрчлөлт">The 2026 change</em></a></li>
    <li><a href="#early"><b>{jan}%</b><span data-mn="их хорогдолтой сум-өвлийг 1 дүгээр сарын 1 гэхэд цаг агаарын мэдээ анзаарсан, гэхдээ олон хуурамч дохиотой.">of heavy-loss winters were flagged by the weather by 1 January, along with many false alarms.</span><em data-mn="Эрт анхааруулга">Early warning</em></a></li>
  </ul>
</div></section>'''
    i = page.index('<section class="herd" id="top"')
    page = page[:i] + short + "\n" + page[i:]
    k = page.rindex("</style>")
    caveat = (pathlib.Path(__file__).parent / "vendor/fonts/caveat.css").read_text(encoding="utf-8")
    page = page[:k] + ILL_CSS + TILE_CSS + CTL_CSS + caveat + NB_CSS + POLISH_CSS + page[k:]
    page = page.replace("</body>", CTL_JS + NB_JS + "</body>", 1)
    return page
