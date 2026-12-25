"""D75: map first. One continuous page (separate pages, D74, were dropped at Delgerbat's request).

Called by 11_build_site.py after site_herd.apply(). Plain string surgery on the built page:
  1. the soum map becomes the opening, with the masthead, a title and a search box for soums
  2. a soum profile appears right under the map when a soum is searched, or picked on the map
  3. then the herd figure and the rest of the story, in the original order
Figures are renumbered in reading order.
"""
import csv
import json
import re

ORDER = ["map", "soum", "top", "winters", "dzud", "two", "insurance", "record", "thresholds", "weather", "early", "data"]

NAV = [("#map", "Map", "Газрын зураг"), ("#top", "Dzud", "Зуд"), ("#insurance", "Insurance", "Даатгал"),
       ("#weather", "Early warning", "Эрт анхааруулга"), ("#data", "Data", "Өгөгдөл")]

FINDER = """<div class="finder">
    <label for="sq" class="vh" data-mn="Сум хайх">Find a soum</label>
    <input id="sq" type="search" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="false" aria-controls="sres" aria-autocomplete="list" placeholder="Find your soum or aimag">
    <ul id="sres" role="listbox" hidden></ul>
  </div>"""

SOUM = """<section class="panel" id="soum" hidden><div class="wrap">
  <article id="sout" aria-live="polite">
    <div class="shead">
      <div><p class="pkicker" data-mn="Сумын танилцуулга">Soum profile</p><h2 class="statement" id="sname"></h2><p class="saimag" id="saimag"></p></div>
      <svg id="sloc" viewBox="0 0 __MW__ __MH__" role="img" aria-label="Where the soum is"><g></g></svg>
    </div>
    <dl class="sfacts" id="sfacts"></dl>
    <p class="fig" id="sfig"></p>
    <div class="schart"><svg id="schart" viewBox="0 0 720 270" role="img" aria-label="Share of adult animals lost each winter in the selected soum"></svg></div>
    <ul class="key" id="skey"></ul>
    <h3 class="subhead" data-mn="Даатгал">Insurance</h3>
    <p class="sp" id="sins"></p>
    <h3 class="subhead" id="swxh"></h3>
    <dl class="sfacts" id="swx"></dl>
    <p class="src" data-mn="Эх сурвалж: хорогдол, малын тоо, малчин өрх, даатгалтай өрх: Үндэсний статистикийн хороо. Босго: Засгийн газрын тогтоолууд (legalinfo.mn). Цаг агаар: ERA5-Land. Бэлчээрийн ногоо: NASA MODIS. Бидний тооцоо.">Sources: losses, herd size and households from the National Statistics Office of Mongolia; thresholds from government resolutions (legalinfo.mn); weather from ERA5-Land; pasture greenness from NASA MODIS. Our calculation.</p>
    <p class="sp"><button type="button" class="linkbtn" id="scopy" data-mn="Энэ сумын холбоосыг хуулах">Copy a link to this soum</button> <span id="scopied" class="mute"></span>
      <button type="button" class="linkbtn" id="sclose" data-mn="Газрын зураг руу буцах" style="margin-left:24px">Back to the map</button></p>
  </article>
</div></section>"""

CSS = '''
/* D75: map first, soum profile under the map */
#map.mapopen{border-top:0;padding-top:60px}
#map .hmast{max-width:46em;margin-bottom:18px;padding-bottom:12px}
#map h1.statement{font-size:clamp(28px,2.7vw,38px);line-height:1.12;max-width:20em;margin-bottom:8px}
.mapintro{display:grid;grid-template-columns:minmax(0,1fr) 24rem;gap:40px;align-items:end;margin-bottom:26px}
.mapintro .sub{margin:0}.mapintro .finder{margin:0}
#soum.panel{padding-top:64px}
.pkicker{margin:0 0 10px;font-size:14px;color:var(--mute);font-weight:500}
.ptitle{font-weight:600;font-size:clamp(32px,3.6vw,46px);line-height:1.1;letter-spacing:-.02em;margin:0 0 14px;max-width:20em}
.page .phead+section.panel{padding-top:56px;border-top:0}
#start.panel{border-top:0;padding-top:40px}
.pnext{display:block;margin:96px 0 0;padding:26px 0 0;border-top:1px solid var(--ink);text-decoration:none;color:var(--ink);max-width:40rem}
.pnext span{display:block;font-size:14px;color:var(--mute);margin-bottom:6px}
.pnext b{font-weight:600;font-size:clamp(22px,2.2vw,28px);line-height:1.25;letter-spacing:-.01em}
.pnext:hover b{text-decoration:underline;text-underline-offset:5px;text-decoration-thickness:1px}
.parts{list-style:none;margin:8px 0 0;padding:0;max-width:52rem;border-top:1px solid var(--rule)}
.parts li{border-bottom:1px solid var(--rule)}
.parts a{display:grid;grid-template-columns:7rem 1fr;gap:4px 24px;padding:20px 0;text-decoration:none;color:var(--slate)}
.parts a .pk{grid-row:span 2;font-size:14px;color:var(--mute);padding-top:4px}
.parts a b{color:var(--ink);font-weight:600;font-size:19px}
.parts a:hover b{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.finder{position:relative;max-width:34rem;margin:0 0 34px}
.finder input{width:100%;font:inherit;font-size:18px;padding:14px 16px;border:1px solid var(--ink);border-radius:4px;background:var(--paper);color:var(--ink)}
.finder input:focus{outline:2px solid var(--blue);outline-offset:2px}
#sres{position:absolute;left:0;right:0;top:100%;margin:4px 0 0;padding:4px 0;list-style:none;background:var(--paper);border:1px solid var(--rule);border-radius:4px;box-shadow:0 8px 24px rgba(20,30,45,.12);z-index:20;max-height:22rem;overflow:auto}
#sres li{padding:10px 16px;cursor:pointer;display:flex;justify-content:space-between;gap:16px}
#sres li span{color:var(--mute);font-size:14.5px}
#sres li[aria-selected=true],#sres li:hover{background:rgba(127,140,160,.12)}
.sugg{list-style:none;margin:0;padding:0;max-width:34rem;border-top:1px solid var(--rule)}
.sugg li{border-bottom:1px solid var(--rule)}
.sugg button{all:unset;box-sizing:border-box;cursor:pointer;display:flex;justify-content:space-between;width:100%;padding:12px 0;color:var(--ink)}
.sugg button span{color:var(--rust);font-variant-numeric:tabular-nums}
.sugg button:hover b,.sugg button:focus-visible b{text-decoration:underline;text-underline-offset:4px}
.sugg button:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.shead{display:grid;grid-template-columns:1fr 220px;gap:24px;align-items:start;margin-bottom:8px}
.shead .statement{margin-bottom:4px}
.saimag{margin:0;color:var(--slate);font-size:17px}
#sloc{width:220px;height:auto}
#sloc path{fill:var(--nodata);stroke:var(--paper);stroke-width:.6}
#sloc path.on{fill:var(--rust)}
.sfacts{margin:22px 0 8px;max-width:46rem;border-top:1px solid var(--rule)}
.sfacts div{display:grid;grid-template-columns:minmax(10rem,18rem) 1fr;gap:16px;padding:12px 0;border-bottom:1px solid var(--rule)}
.sfacts dt{color:var(--slate)}
.sfacts dd{margin:0;color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums}
.sfacts dd span{font-weight:400;color:var(--mute);margin-left:8px}
.schart{max-width:760px}
.schart svg{width:100%;height:auto;display:block}
.schart text{font-size:12px;fill:var(--mute)}
@media (max-width:640px){.schart text{font-size:11px}}
.schart .gl{stroke:var(--rule)}
.schart .b0{fill:var(--slate);opacity:.35}.schart .b1{fill:var(--rust)}
.schart .th{stroke:var(--ink);stroke-width:2;fill:none}
.schart .nat{stroke:var(--blue);stroke-width:2.5}
.schart .val{fill:var(--ink);font-weight:600}
.key{list-style:none;display:flex;flex-wrap:wrap;gap:8px 22px;padding:0;margin:12px 0 0;font-size:14px;color:var(--slate)}
.key i{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:8px;vertical-align:-1px}
.key i.ln{height:2px;border-radius:0;vertical-align:3px;width:16px}
.sp{max-width:40rem;line-height:1.6;color:var(--slate);font-size:17px}
.linkbtn{all:unset;cursor:pointer;color:var(--blue);text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.linkbtn:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.mute{color:var(--mute);font-size:14px}
.solink{display:inline-block;margin-top:8px;color:var(--blue)}
.tabbar{display:none}
@media (max-width:760px){
  #map.mapopen{padding-top:76px}
  .mapintro{grid-template-columns:1fr;gap:18px}
  .shead{grid-template-columns:1fr;gap:6px}#sloc{width:160px}
  .sfacts div{grid-template-columns:1fr;gap:2px}
  .parts a{grid-template-columns:1fr}.parts a .pk{grid-row:auto;padding:0}
  .tabbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:40;background:var(--page);border-top:1px solid var(--rule);
    padding:6px 4px calc(6px + env(safe-area-inset-bottom));justify-content:space-around}
  .tabbar a{flex:1;text-align:center;font-size:12.5px;line-height:1.2;white-space:nowrap;min-height:44px;display:flex;align-items:center;justify-content:center;color:var(--slate);text-decoration:none;padding:8px 2px;border-radius:4px}
  .tabbar a[aria-current=true]{color:var(--ink);font-weight:600;background:rgba(127,140,160,.12)}
  body{padding-bottom:64px}
}
'''

JS = r'''<script>
/* D75: find a soum (search box on the map, or a click on the map) and show its profile under the map */
(()=>{
const THR=__THRJ__;
/* ---------- Your soum ---------- */
const $=id=>document.getElementById(id);
const fmt=n=>Math.round(n).toLocaleString('en-US');
const W=y=>LANG==='mn'?(y-1)+'-'+y:(y-1)+'/'+String(y).slice(2);
const pct=x=>(Math.round(x*10)/10).toFixed(1)+'%';
const PH=['Find your soum or aimag','Сум, аймгаа хайх'];
// letters folded so that Öndör, Ondor, Undur and Өндөр all find the same soum
const norm=s=>(s||'').toLowerCase().replace(/[öø]/g,'o').replace(/ü/g,'u').replace(/[^a-zа-яёөү0-9]/g,'');
const TR={а:'a',б:'b',в:'v',г:'g',д:'d',е:'e',ё:'yo',ж:'j',з:'z',и:'i',й:'i',к:'k',л:'l',м:'m',н:'n',о:'o',ө:'o',п:'p',р:'r',с:'s',т:'t',у:'u',ү:'u',ф:'f',х:'kh',ц:'ts',ч:'ch',ш:'sh',щ:'sh',ъ:'',ы:'y',ь:'',э:'e',ю:'yu',я:'ya'};
const ALT={ө:'u',х:'h',ц:'c',ж:'zh',е:'ye',й:'y'};
const lat=(s,alt)=>[...(s||'').toLowerCase()].map(c=>alt&&ALT[c]!==undefined?ALT[c]:TR[c]!==undefined?TR[c]:c).join('');
const CYR=/[а-яёөү]/i;
// exact soum name first, then names that start with it, then names that contain it, then aimag matches
const rank=(o,k)=>{const ns=[o.ne,o.nm,lat(o.nm),lat(o.nm,1)].map(norm);return ns.some(n=>n===k)?0:ns.some(n=>n.indexOf(k)===0)?1:ns.some(n=>n.indexOf(k)>=0)?2:3;};
const LIST=[],BYCODE={};
S.forEach((s,i)=>{if(!s.c||!s.v||!Object.keys(s.v).length)return;if(BYCODE[s.c]){BYCODE[s.c].idx.push(i);return;}
  const o={c:s.c,ne:s.ne,nm:s.nm,ae:s.ae,am:s.am,v:s.v,idx:[i],ub:s.c.charAt(0)==='5',k:norm([s.ne,s.nm,s.ae,s.am,lat(s.nm),lat(s.nm,1),lat(s.am),lat(s.am,1)].join(' '))};LIST.push(o);BYCODE[s.c]=o;});
const nameOf=o=>o.ub?T(o.ne+' district',o.nm+' дүүрэг'):T(o.ne,o.nm+' сум');
const aimagOf=o=>o.ub?T('Ulaanbaatar city','Улаанбаатар хот'):T(o.ae+' aimag',o.am+' аймаг');
// when the typed name is in the other script, show that spelling too, so the match is easy to recognise
const alsoOf=o=>{const typedCyr=CYR.test(q.value);return LANG==='mn'?(!typedCyr&&q.value?' ('+o.ne+')':''):(typedCyr?' ('+o.nm+')':'');};
// locator
const loc=$('sloc').querySelector('g'),ns='http://www.w3.org/2000/svg';
S.forEach((s,i)=>{const p=document.createElementNS(ns,'path');p.setAttribute('d',s.d);p.dataset.i=i;loc.appendChild(p);});
const locP=[...loc.children];
// search
const q=$('sq'),res=$('sres');let hits=[],act=-1,cur=null;
function list(){const k=norm(q.value);if(!k){res.hidden=true;q.setAttribute('aria-expanded','false');return;}
  hits=LIST.filter(o=>o.k.indexOf(k)>=0).map(o=>[o,rank(o,k)]).sort((a,b)=>a[1]-b[1]).map(x=>x[0]).slice(0,10);act=hits.length?0:-1;
  res.innerHTML=hits.length?hits.map((o,j)=>'<li role="option" id="so'+j+'" aria-selected="'+(j===act)+'" data-c="'+o.c+'"><b>'+nameOf(o)+alsoOf(o)+'</b><span>'+aimagOf(o)+'</span></li>').join('')
    :'<li aria-disabled="true"><span>'+T('No soum matches that name.','Ийм нэртэй сум олдсонгүй.')+'</span></li>';
  res.hidden=false;q.setAttribute('aria-expanded','true');q.setAttribute('aria-activedescendant',act>=0?'so'+act:'');}
function mark(){[...res.children].forEach((li,j)=>li.setAttribute('aria-selected',String(j===act)));q.setAttribute('aria-activedescendant',act>=0?'so'+act:'');
  const li=res.children[act];if(li)li.scrollIntoView({block:'nearest'});}
q.addEventListener('input',list);
q.addEventListener('keydown',e=>{if(res.hidden)return;
  if(e.key==='ArrowDown'){act=Math.min(hits.length-1,act+1);mark();e.preventDefault();}
  else if(e.key==='ArrowUp'){act=Math.max(0,act-1);mark();e.preventDefault();}
  else if(e.key==='Enter'&&act>=0){pick(hits[act].c,true);e.preventDefault();}
  else if(e.key==='Escape'){res.hidden=true;q.setAttribute('aria-expanded','false');}});
res.addEventListener('mousedown',e=>{const li=e.target.closest('li[data-c]');if(li){e.preventDefault();pick(li.dataset.c,true);}});
q.addEventListener('blur',()=>setTimeout(()=>{res.hidden=true;q.setAttribute('aria-expanded','false');},120));
function reset(){cur=null;$('soum').hidden=true;}
function pick(code,go){const o=BYCODE[code];if(!o){reset();return;}cur=o;res.hidden=true;q.value='';q.setAttribute('aria-expanded','false');
  try{history.replaceState(null,'','#soum/'+code);}catch(e){}
  $('soum').hidden=false;renderSoum();
  // keep the map in step: outline the soum and fill the map's side panel
  if(typeof selp!=='undefined'){const p=document.querySelector('#soums path.s[data-i="'+o.idx[0]+'"]');if(p){sel=o.idx[0];selp.setAttribute('d',p.getAttribute('d'));window.render(panel,sel);}}
  if(go){const el=$('soum'),y=el.getBoundingClientRect().top+scrollY-72;if(window.dzLenis)dzLenis.scrollTo(y,{duration:1});else scrollTo({top:y,behavior:'smooth'});}}
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#soum/"]');if(!a)return;e.preventDefault();e.stopImmediatePropagation();pick(a.getAttribute('href').slice(6),true);},true);
function row(dt,dd,note){return '<div><dt>'+dt+'</dt><dd>'+dd+(note?'<span>'+note+'</span>':'')+'</dd></div>';}
function renderSoum(){const o=cur;if(!o)return;
  const v=o.v,yrs=Object.keys(v).map(Number).sort((a,b)=>a-b),th=THR[o.c]||{};
  $('sname').textContent=nameOf(o);$('saimag').textContent=aimagOf(o);
  locP.forEach(p=>p.classList.toggle('on',o.idx.indexOf(+p.dataset.i)>=0));
  const g=(y,k)=>v[y]&&v[y][k]!=null?v[y][k]:null;
  let worst=null;yrs.forEach(y=>{const p=g(y,0);if(p!=null&&(worst==null||p>g(worst,0)))worst=y;});
  let f='';
  const h25=g(2025,2);if(h25!=null)f+=row(T('Adult animals, start of 2025','Том малын тоо, 2025 оны эхэнд'),fmt(h25));
  const p24=g(2024,0);if(p24!=null)f+=row(T('Lost in the 2023/24 dzud','2023-2024 оны зудад хорогдсон'),pct(p24),
    T(fmt(g(2024,1))+' animals; Mongolia '+pct(NAT['2024']),fmt(g(2024,1))+' толгой; улсын дундаж '+pct(NAT['2024'])));
  if(worst!=null)f+=row(T('Worst winter since 2011/12','2011-2012 оноос хойших хамгийн хүнд өвөл'),W(worst)+', '+pct(g(worst,0)),
    T('Mongolia that winter: '+pct(NAT[worst]),'тэр өвөл улсын дундаж '+pct(NAT[worst])));
  if(th['2026']!=null)f+=row(T('Insurance threshold, 2026–2028','Даатгалын нэгдүгээр босго, 2026–2028'),th['2026']+'%',
    th['2025']!=null?T(th['2025']+'% in 2025',(th['2025']+'% байсан (2025)')):'');
  const u=g(2025,7);if(u!=null)f+=row(T('Herder households insured, winter 2024/25','Даатгалтай малчин өрх, 2024-2025 оны өвөл'),Math.round(u)+'%',
    T(fmt(g(2025,8))+' of '+fmt(g(2025,9)),fmt(g(2025,9))+' өрхийн '+fmt(g(2025,8))));
  $('sfacts').innerHTML=f;
  // chart
  $('sfig').textContent=T('Figure. Share of adult animals lost each winter in '+o.ne+', with the insurance threshold','Зураг. '+o.nm+' сумын өвөл бүрийн том малын хорогдлын хувь, даатгалын босготой харьцуулсан');
  const svg=$('schart'),narrow=innerWidth<640,Wd=narrow?380:720,Ht=narrow?240:270,L=narrow?40:40,R=narrow?20:10,Tp=26,B=32,n=yrs.length,slot=(Wd-L-R)/n,bw=slot*.62;svg.setAttribute('viewBox','0 0 '+Wd+' '+Ht);
  let mx=8;yrs.forEach(y=>{mx=Math.max(mx,g(y,0)||0,NAT[y]||0,th[y]||0);});const step=mx>40?20:mx>20?10:5;mx=Math.ceil(mx/step)*step;
  const Y=x=>Tp+(Ht-Tp-B)*(1-x/mx);let s='';
  for(let t=0;t<=mx;t+=step)s+='<line class="gl" x1="'+L+'" x2="'+(Wd-R)+'" y1="'+Y(t)+'" y2="'+Y(t)+'"/><text x="'+(L-8)+'" y="'+(Y(t)+4)+'" text-anchor="end">'+t+'%</text>';
  yrs.forEach((y,j)=>{const x=L+j*slot+(slot-bw)/2,p=g(y,0),t=th[y];
    if(p!=null){const over=t!=null&&p>t;s+='<rect class="'+(over?'b1':'b0')+'" x="'+x.toFixed(1)+'" y="'+Y(p).toFixed(1)+'" width="'+bw.toFixed(1)+'" height="'+(Y(0)-Y(p)).toFixed(1)+'"><title>'+W(y)+': '+pct(p)+(t!=null?T(' (threshold '+t+'%)',' (босго '+t+'%)'):'')+'</title></rect>';
      if(y===worst)s+='<text class="val" x="'+(x+bw/2)+'" y="'+(Y(p)-7)+'" text-anchor="middle">'+pct(p)+'</text>';}
    if(t!=null)s+='<line class="th" x1="'+(L+j*slot+2)+'" x2="'+(L+(j+1)*slot-2)+'" y1="'+Y(t)+'" y2="'+Y(t)+'"/>';
    if(NAT[y]!=null)s+='<line class="nat" x1="'+(x+bw*.2)+'" x2="'+(x+bw*.8)+'" y1="'+Y(NAT[y])+'" y2="'+Y(NAT[y])+'"/>';
    if((narrow?(n-1-j)%4===0:(n-1-j)%2===0))s+='<text x="'+(x+bw/2)+'" y="'+(Ht-10)+'" text-anchor="middle">'+W(y)+'</text>';});
  svg.innerHTML=s;svg.setAttribute('aria-label',$('sfig').textContent);
  $('skey').innerHTML='<li><i style="background:var(--rust)"></i>'+T('Lost, above the threshold','Хорогдол, босгоос дээш')+'</li><li><i style="background:var(--slate);opacity:.35"></i>'+T('Lost, below the threshold or before 2014/15','Хорогдол, босгоос доош эсвэл 2014-2015 оноос өмнө')+'</li><li><i class="ln" style="background:var(--ink)"></i>'+T('First insurance threshold','Даатгалын нэгдүгээр босго')+'</li><li><i class="ln" style="background:var(--blue)"></i>'+T('Mongolia','Улсын дундаж')+'</li>';
  // insurance text
  const ins=yrs.filter(y=>y>=2015&&th[y]!=null&&g(y,0)!=null),over=ins.filter(y=>g(y,0)>th[y]);
  let t1=!ins.length?'':over.length?T('In '+over.length+' of the '+ins.length+' winters since 2014/15, the soum\'s losses were above its threshold: '+over.map(W).join(', ')+'.',
    '2014-2015 оноос хойшх '+ins.length+' өвлийн '+over.length+'-д нь сумын хорогдол босгоос давсан: '+over.map(W).join(', ')+'.')
    :T('In none of the '+ins.length+' winters since 2014/15 were the soum\'s total losses above its threshold.','2014-2015 оноос хойшх '+ins.length+' өвлийн алинд нь ч сумын нийт хорогдол босгоос давсангүй.');
  t1+=' '+T('Insurance pays species by species, so in other winters herders could still be paid for a species that passed the threshold.','Даатгал мал төрөл тус бүрээр нөхөн төлбөр олгодог тул бусад өвөлд ч босго давсан төрлийн малд нөхөн төлбөр олгосон байж болно.');
  $('sins').textContent=t1;
  // weather in the worst winter
  $('swxh').textContent=worst!=null?T('Weather in the worst winter, '+W(worst),'Хамгийн хүнд өвлийн цаг агаар, '+W(worst)):'';
  let w='';if(worst!=null){const sn=g(worst,3),tp=g(worst,4),rn=g(worst,5),gr=g(worst,10);
    if(sn!=null)w+=row(T('Snow','Цас'),Math.abs(sn).toFixed(1)+T(' cm',' см'),sn>=0?T('deeper than usual','дунджаас зузаан'):T('less than usual','дунджаас нимгэн'));
    if(tp!=null)w+=row(T('Temperature','Агаарын температур'),Math.abs(tp).toFixed(1)+' °C',tp<=0?T('colder than usual','дунджаас хүйтэн'):T('warmer than usual','дунджаас дулаан'));
    if(worst===2024)w+=row(T('Rain the summer before','Өмнөх зуны хур тунадас'),T('Not shown','Харуулаагүй'),T('the satellite estimate for summer 2023 is unreliable','2023 оны зуны тооцоо найдваргүй'));
    else if(rn!=null)w+=row(T('Rain the summer before','Өмнөх зуны хур тунадас'),Math.round(rn)+'%',T('of usual','дунджийн'));
    if(gr!=null)w+=row(T('Pasture greenness the summer before','Өмнөх зуны бэлчээрийн ногоо'),Math.round(gr)+'%',T('of usual','дунджийн'));}
  $('swx').innerHTML=w;$('scopied').textContent='';}
$('scopy').onclick=()=>{if(!cur)return;const u=location.origin+location.pathname+'#soum/'+cur.c;
  (navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(()=>{$('scopied').textContent=T('Copied.','Хуулсан.');},()=>{$('scopied').textContent=u;});};
const _setLang=setLang;setLang=function(l){_setLang(l);q.placeholder=T(PH[0],PH[1]);if(cur)renderSoum();if(!res.hidden)list();};
let wasNarrow=innerWidth<640;addEventListener('resize',()=>{const nw=innerWidth<640;if(nw!==wasNarrow){wasNarrow=nw;if(cur)renderSoum();}});
q.placeholder=T(PH[0],PH[1]);
reset();const h0=location.hash;if(h0.indexOf('#soum/')===0)addEventListener('load',()=>setTimeout(()=>pick(h0.slice(6),true),200));
addEventListener('hashchange',()=>{const h=location.hash;if(h.indexOf('#soum/')===0&&(!cur||cur.c!==h.slice(6)))pick(h.slice(6),true);});
$('sclose').onclick=()=>{reset();try{history.replaceState(null,'','#map');}catch(e){}const y=$('map').getBoundingClientRect().top+scrollY-64;if(window.dzLenis)dzLenis.scrollTo(y,{duration:1});else scrollTo({top:y,behavior:'smooth'});};
})();
</script>
'''


def take_section(page, sid):
    m = re.search(r'<section[^>]*\bid="%s"' % sid, page)
    assert m, sid
    end = page.index("</section>", m.start()) + len("</section>")
    return page[:m.start()] + page[end:], page[m.start():end]


def R(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:70])
    return s.replace(a, b)


def thresholds_json(root):
    th = {}
    with open(root / "data/processed/insurance_thresholds_2015_2028.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            y = int(r["insurance_year"])
            if y <= 2026:
                v = float(r["first_threshold_pct"])
                th.setdefault(r["soum_code"], {})[str(y)] = int(v) if v == int(v) else v
    return json.dumps(th, separators=(",", ":"))



def apply(page, root, mw, mh):
    secs = {}
    for sid in ORDER:
        if sid != "soum":
            page, secs[sid] = take_section(page, sid)
    secs["soum"] = SOUM.replace("__MW__", mw).replace("__MH__", mh)
    # the masthead moves from the herd figure to the top of the map; the herd title becomes a section title
    mast = re.search(r'<p class="hmast".*?</p>', secs["top"], flags=re.S).group(0)
    secs["top"] = secs["top"].replace(mast, "", 1)
    secs["top"] = re.sub(r'<div class="hact">.*?</div>', "", secs["top"], count=1, flags=re.S)
    secs["top"] = re.sub(r'<h1 class="hh1"(.*?)</h1>', r'<h2 class="hh1"\1</h2>', secs["top"], count=1, flags=re.S)
    mp = secs["map"]
    mp = R(mp, '<section class="panel" id="map"><div class="wrap">', '<section class="panel mapopen" id="map"><div class="wrap">\n  <div class="mapintro"><div class="mi-text">')
    mp = R(mp, '<h2 class="statement" data-mn="Сум бүрийн хорогдол, 2011-2012 оноос хойш өвөл бүрээр.">Losses in every soum, each winter since 2011/12.</h2>',
           '<h1 class="statement" data-mn="Монголын сум бүрийн малын хорогдол, 2011-2012 оноос хойш өвөл бүрээр">Livestock losses in every soum of Mongolia, each winter since 2011/12</h1>')
    mp = R(mp, '<p class="sub" data-mn="Монгол Улс 330 сумтай. Үзүүлэлт, өвлөө сонгоно уу.">Mongolia has 330 soums. Pick what to show and a winter.</p>',
           '<p class="sub" data-mn="Зуд гэдэг нь мал бэлчээрт өл залгаж чадахгүй болж, олноороо хорогддог өвлийн гамшиг. Монгол Улс 330 сумтай.">A dzud is a winter disaster in which animals cannot graze and many die. Mongolia has 330 soums, its rural districts.</p></div>\n  ' + FINDER + '</div>')
    secs["map"] = mp
    i, j = page.index("<main>"), page.index("</main>")
    leftover = page[i + 6:j]
    assert "<section" not in leftover
    page = page[:i] + "<main>\n" + leftover.strip() + "\n" + "\n".join(secs[s] for s in ORDER) + "\n</main>" + page[j + 7:]
    # figures in reading order: map 1, herd 2, history 3 (4-7 unchanged)
    for a, b in (("Figure 3. Soum figures", "@@F1@@ Soum figures"), ("Зураг 3. Сумын үзүүлэлт", "@@Z1@@ Сумын үзүүлэлт"),
                 ("Figure 1. The herd today", "@@F2@@ The herd today"), ("Зураг 1. Өнөөгийн мал сүрэг", "@@Z2@@ Өнөөгийн мал сүрэг"),
                 ("Figure 2. Share of adult", "@@F3@@ Share of adult"), ("Зураг 2. Өвөл бүр хорогдсон", "@@Z3@@ Өвөл бүр хорогдсон")):
        assert a in page, a
        page = page.replace(a, b)
    for k in "123":
        page = page.replace(f"@@F{k}@@", f"Figure {k}.").replace(f"@@Z{k}@@", f"Зураг {k}.")
    page = page.replace('<b data-mn="Зудын эрсдэл">Pricing Dzud Risk</b>',
                        '<a class="brand" href="#map"><b data-mn="Зудын эрсдэл">Pricing Dzud Risk</b></a>', 1)
    nav = "".join(f'<a href="{h}" data-mn="{mn}">{en}</a>' for h, en, mn in NAV)
    page, n = re.subn(r'<nav aria-label="Sections">.*?</nav>', f'<nav aria-label="Sections">{nav}</nav>', page, count=1, flags=re.S)
    assert n == 1
    # D86: the phone tab bar keeps four short labels that never wrap (Early warning stays in the top menu)
    tabs = "".join(f'<a href="{h}" data-mn="{"Сумд" if h == "#map" else mn}">{en}</a>' for h, en, mn in NAV if h != "#weather")
    page = page.replace("</main>", f'</main>\n<nav class="tabbar" aria-label="Sections">{tabs}</nav>', 1)
    # the menu underline (D71) also follows on the phone tab bar
    page = R(page, """const links=[...document.querySelectorAll('.bar nav a[href^="#"]')]""",
             """const links=[...document.querySelectorAll('.bar nav a[href^="#"],.tabbar a[href^="#"]')]""")
    k = page.rindex("</style>")
    page = page[:k] + CSS + page[k:]
    page = page.replace("</body>", JS.replace("__THRJ__", thresholds_json(root)) + "</body>", 1)
    return page
