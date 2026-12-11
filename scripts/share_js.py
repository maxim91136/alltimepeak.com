"""Share bar shared by the sport and the economy page (Steve 2026-12-09: "wo sind die Teilen-Buttons").

Plain links, opened only on a click: nothing of WhatsApp or LinkedIn is loaded with the page, no script, no cookie,
no counter. Each page registers providers in SHP: SHP[name](arg) returns {text, url} for the state the reader sees.
The bar is written as shareBar('name:arg'). The page code must define `lang` and `esc`; this code goes first in the file.
"""

SHARE_JS = r"""
// ---------- share bar (scripts/share_js.py)
const SH={de:{l:'Teilen:',n:'Teilen …',c:'Link kopieren',ok:'Link kopiert. Füg ihn ein, wo du willst.'},
 en:{l:'Share:',n:'Share …',c:'Copy link',ok:'Link copied. Paste it anywhere.'}},SHP={};
function shareBar(key){const s=SH[lang];return `<div class="shr" data-shr="${esc(key)}"><span class="shl">${s.l}</span>${navigator.share?`<button type="button" class="nat" data-sh="nat">${s.n}</button>`:''}<button type="button" data-sh="wa">WhatsApp</button><button type="button" data-sh="li">LinkedIn</button><button type="button" data-sh="cp">${s.c}</button><span class="shm" aria-live="polite"></span></div>`}
function shareBase(){return location.origin+location.pathname+'?lang='+lang}
document.addEventListener('click',e=>{const b=e.target.closest('[data-sh]');if(!b)return;const box=b.closest('[data-shr]'),k=box.dataset.shr,i=k.indexOf(':'),p=SHP[i<0?k:k.slice(0,i)];if(!p)return;
 const d=p(i<0?'':k.slice(i+1)),u=encodeURIComponent,m=box.querySelector('.shm'),h=b.dataset.sh;
 if(h==='nat'){navigator.share({title:'AllTimePeak.com',text:d.text,url:d.url}).catch(()=>{});return}
 if(h==='cp'){const ok=()=>{m.textContent=SH[lang].ok};try{navigator.clipboard.writeText(d.text+' '+d.url).then(ok,()=>{m.textContent=d.url})}catch(z){m.textContent=d.url}return}
 const to=h==='wa'?'https://wa.me/?text='+u(d.text+' '+d.url):'https://www.linkedin.com/sharing/share-offsite/?url='+u(d.url);
 window.open(to,'_blank','noopener')});
"""

SHARE_CSS = (".shr{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px;margin:20px auto 0}"
             ".shr .shl{font:600 13px/1 var(--sans);color:var(--mute);margin-right:2px}"
             ".shr button{font:600 13.5px/1 var(--sans);padding:9px 14px;border-radius:999px;border:1px solid var(--line);"
             "background:var(--surf,rgba(255,255,255,.04));color:var(--ink);cursor:pointer}"
             ".shr button:hover,.shr button:focus-visible{border-color:var(--gold)}"
             ".shr button.nat{background:var(--gold);color:var(--on,#141c33);border-color:transparent}"
             ".shr .shm{flex-basis:100%;text-align:center;font-size:13px;color:var(--mute);min-height:1.2em}")
