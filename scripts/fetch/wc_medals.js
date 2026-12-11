// Run in a browser tab on en.wikipedia.org (e.g. Special:BlankPage). Builds individual World Championship medal counts
// per athlete (relays left out) from the four Wikipedia medallist lists; output lines sport|gender|name|gold|silver|bronze.
// Used 2026-12-04 for data/raw/open/world_championships_golds.txt (revisions in that file's header).
function grid(t){const g=[];[...t.rows].forEach((r,i)=>{g[i]=g[i]||[];let c=0;for(const cell of r.cells){while(g[i][c])c++;const rs=+cell.rowSpan||1,cs=+cell.colSpan||1;for(let a=0;a<rs;a++)for(let b=0;b<cs;b++){g[i+a]=g[i+a]||[];g[i+a][c+b]=cell}c+=cs}});return g}
const isCountry=a=>{const p=a.previousElementSibling;return (p&&/flagicon/.test(p.className||''))||(a.closest('.flagicon'))||(a.parentElement&&/flagicon/.test(a.parentElement.className||''))};
async function wcMedals(){
 const T=['List of World Athletics Championships medalists (men)','List of World Athletics Championships medalists (women)','List of World Aquatics Championships medalists in swimming (men)','List of World Aquatics Championships medalists in swimming (women)'];
 const agg={};
 for(const t of T){const swim=t.includes('Aquatics');const j=await fetch('/w/api.php?action=parse&format=json&redirects=1&prop=text|revid&page='+encodeURIComponent(t)).then(r=>r.json());
  const d=new DOMParser().parseFromString(j.parse.text['*'],'text/html');d.querySelectorAll('sup,style').forEach(e=>e.remove());
  const key=(swim?'swimming':'athletics')+(t.includes('(women)')?'|W':'|M');let ev='';
  for(const e of d.querySelectorAll('h2,h3,h4,table.wikitable')){if(/^H/.test(e.tagName)){ev=e.textContent.trim();continue}if(/relay/i.test(ev))continue;
   const g=grid(e);const hdr=g[0].map(c=>c.textContent.trim().toLowerCase());const idx={gold:hdr.indexOf('gold'),silver:hdr.indexOf('silver'),bronze:hdr.indexOf('bronze')};if(idx.gold<0)continue;let prev=null;
   for(let i=1;i<g.length;i++){const row=g[i];const y=((row[0]||{}).textContent||'').match(/\d{4}/);if(!y)continue;const sig=y[0]+'|'+row.map(c=>c&&c.textContent).join('|');if(sig===prev)continue;prev=sig;
    for(const [m,ci] of Object.entries(idx)){if(ci<0||!row[ci])continue;
     let ppl=[...row[ci].querySelectorAll('a')].filter(a=>a.textContent.trim()&&!/ at the |details|Championships|Olympics/i.test(a.title||'')&&!/^\(?[A-Z]{3}\)?$/.test(a.textContent.trim())&&!(swim&&isCountry(a))).map(a=>a.textContent.trim());
     if(/Long jump/.test(ev)&&!swim)ppl=ppl.filter((_,i)=>i%2===0);
     for(const p of ppl){const k=key+'|'+p;agg[k]=agg[k]||{gold:0,silver:0,bronze:0};agg[k][m]++}}}}}
 return Object.entries(agg).map(([k,v])=>k+'|'+v.gold+'|'+v.silver+'|'+v.bronze).sort();
}
