/* AllTimePeak.com name search: built by scripts/search_index.py. Static index, runs in the browser, stores nothing. */
(()=>{'use strict';
const T={de:{b:'Suchen',ph:'Name, z. B. Pelé oder Newton',lab:'Name suchen',hint:'Sportlerinnen, Sportler und historische Figuren. Akzente und kleine Tippfehler sind egal.',none:'Kein Treffer. Gesucht wird in Sport und Geschichte, nicht in Wirtschaft.',load:'Lädt …',err:'Die Suche konnte nicht geladen werden.',pl:'Platz',sp:'Sport',hi:'Geschichte',cl:'Schließen'},
 en:{b:'Search',ph:'Name, e.g. Pelé or Newton',lab:'Search a name',hint:'Athletes and historical figures. Accents and small typos do not matter.',none:'No match. The search covers sport and history, not the economy.',load:'Loading …',err:'The search could not be loaded.',pl:'place',sp:'Sport',hi:'History',cl:'Close'}};
const L=()=>document.documentElement.lang==='en'?'en':'de',esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MAP={'ß':'ss','æ':'ae','œ':'oe','ø':'o','ł':'l','đ':'d','ð':'d','þ':'th','ı':'i','ŀ':'l'};
const norm=s=>String(s).toLowerCase().replace(/[ßæœøłđðþıŀ]/g,c=>MAP[c]).normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
let IX=null,P=null,box,inp,out,sel=-1,res=[];
function load(){if(P)return P;P=fetch('/search.json?v=c2490ae23a',{credentials:'omit'}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{
 IX=j.e.map(e=>{const a=norm(e[0]),b=e[1]?norm(e[1]):'',t=[...new Set((a+' '+b).split(' ').filter(Boolean))];return {e,a,b,t}});IX.G=j.g}).catch(()=>{P=null;throw 0});return P}
// edit distance with transpositions, stops early above m; typos allowed: 1 from 4 letters, 2 from 7 (against the whole word, from 5 letters also its start)
function ed(a,b,m){if(Math.abs(a.length-b.length)>m)return m+1;let p2=null,p=[...Array(b.length+1).keys()];
 for(let i=1;i<=a.length;i++){const c=[i];let lo=i;for(let j=1;j<=b.length;j++){let v=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));
  if(p2&&i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])v=Math.min(v,p2[j-2]+1);c.push(v);if(v<lo)lo=v}if(lo>m)return m+1;p2=p;p=c}return p[b.length]}
const tol=n=>n>=7?2:n>=4?1:0;
function tok(q,t){let s=0;for(const w of t){if(w===q)return 4;if(w.startsWith(q))s=Math.max(s,3);else{const m=tol(q.length);if(m&&s<2){
 const d=Math.min(ed(q,w,m),q.length>=5&&w.length>q.length?ed(q,w.slice(0,q.length),m):m+1);if(d<=m)s=Math.max(s,2-d*.4)}}}return s}
function find(q){const Q=norm(q);if(!Q)return [];const qs=Q.split(' '),R=[];
 for(const x of IX){let s=0,ok=true;for(const w of qs){const v=tok(w,x.t);if(!v){ok=false;break}s+=v}if(!ok)continue;
  if(x.a.startsWith(Q)||x.b.startsWith(Q))s+=3;if(x.a===Q||x.b===Q)s+=3;R.push([s,x])}
 R.sort((a,b)=>b[0]-a[0]||(a[1].e[3]||999)-(b[1].e[3]||999)||a[1].e[0].length-b[1].e[0].length);return R.slice(0,10).map(r=>r[1].e)}
function url(e){const g=IX.G[e[2]];return g[2]+encodeURIComponent(e[4])}
function draw(){const t=T[L()],q=inp.value;if(!q.trim()){out.innerHTML=`<p class="atp-sh">${t.hint}</p>`;res=[];return}
 if(!IX){out.innerHTML=`<p class="atp-sh">${t.load}</p>`;load().then(draw,()=>{out.innerHTML=`<p class="atp-sh">${t.err}</p>`});return}
 res=find(q);sel=res.length?0:-1;const de=L()==='de';
 out.innerHTML=res.length?`<ul role="listbox" id="atpSL">${res.map((e,i)=>{const g=IX.G[e[2]],nm=de&&e[1]?e[1]:e[0],al=e[1]?(de?e[0]:e[1]):'';
  return `<li role="option" id="atpSO${i}" aria-selected="${i===sel}"><a href="${esc(url(e))}"><span class="atp-sk">${g[2].startsWith('/sport')?t.sp:t.hi}</span><b>${esc(nm)}</b>${al&&norm(al)!==norm(nm)?` <i>${esc(al)}</i>`:''}<small>${esc(de?g[1]:g[0])}${e[3]?' · '+t.pl+' '+e[3]:''}</small></a></li>`}).join('')}</ul>`:`<p class="atp-sh">${t.none}</p>`;
 inp.setAttribute('aria-activedescendant',res.length?'atpSO0':'')}
function mark(){out.querySelectorAll('li').forEach((li,i)=>{li.setAttribute('aria-selected',i===sel);if(i===sel)li.scrollIntoView({block:'nearest'})});inp.setAttribute('aria-activedescendant',sel>=0?'atpSO'+sel:'')}
function open(){const t=T[L()];if(!box){box=document.createElement('div');box.className='atp-sp';box.id='atpSP';box.hidden=true;
  box.innerHTML='<div class="atp-sw"><div class="atp-sf"><input type="search" id="atpSI" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="go" role="combobox" aria-expanded="true" aria-controls="atpSL" aria-autocomplete="list"><button class="atp-sx" type="button"></button></div><div class="atp-so" aria-live="polite"></div></div>';
  document.body.appendChild(box);inp=box.querySelector('input');out=box.querySelector('.atp-so');
  inp.addEventListener('input',draw);
  inp.addEventListener('keydown',e=>{if(e.key==='ArrowDown'&&res.length){sel=(sel+1)%res.length;mark();e.preventDefault()}else if(e.key==='ArrowUp'&&res.length){sel=(sel-1+res.length)%res.length;mark();e.preventDefault()}
   else if(e.key==='Enter'&&sel>=0){e.preventDefault();go(url(res[sel]))}else if(e.key==='Escape')close()});
  box.addEventListener('click',e=>{if(e.target===box||e.target.closest('.atp-sx')){close();return}const a=e.target.closest('a');if(a){e.preventDefault();go(a.getAttribute('href'))}})}
 inp.placeholder=t.ph;inp.setAttribute('aria-label',t.lab);const x=box.querySelector('.atp-sx');x.textContent='×';x.setAttribute('aria-label',t.cl);
 box.hidden=false;document.getElementById('atpS').setAttribute('aria-expanded','true');inp.focus();inp.select();draw();load().catch(()=>{})}
function close(back=true){if(!box||box.hidden)return;box.hidden=true;const b=document.getElementById('atpS');b.setAttribute('aria-expanded','false');if(back)b.focus()}
function go(h){close(false);const u=new URL(h,location.href);if(u.pathname===location.pathname){if(location.hash===u.hash)dispatchEvent(new HashChangeEvent('hashchange'));else location.hash=u.hash}else location.href=u.href}
function label(){const b=document.getElementById('atpS');if(!b)return;const t=T[L()];b.setAttribute('aria-label',t.lab);b.title=t.lab;b.querySelector('span').textContent=t.b}
function init(){const b=document.getElementById('atpS');if(!b)return;b.hidden=false;label();b.addEventListener('click',()=>box&&!box.hidden?close():open());
 new MutationObserver(()=>{label();if(box&&!box.hidden){open()}}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
 document.addEventListener('keydown',e=>{if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!/^(INPUT|TEXTAREA|SELECT)$/.test((e.target.tagName||''))&&!e.target.isContentEditable){e.preventDefault();open()}})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
