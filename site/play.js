/* global PLAY -- defined in play-data.js, loaded first */
/* Duel and time travel, the two play pages (/duel/, /time-travel/). Same data and rules as the AllTimePeak app. */
'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark';
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const PAGE=document.body.dataset.page==='time'?'time':'duel',N=10,MIN=1800,MAX=2026;
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th');
const T={de:{
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',bk:'Bücher',gm:'Videospiele',imp:'Impressum',dat:'Datenschutz',
 src:'Quellen: die Daten der Bereiche Sport, Wirtschaft, Geschichte, Bücher, Videospiele und Fragen.',
 dTi:'AllTimePeak.com – Duell: Wer lag weiter vorn?',dKick:n=>n?'DUELL DES TAGES · NR. '+n:'FREIES SPIEL · 10 RUNDEN',dH1:'Wer lag weiter vorn?',
 dSub:'Zwei Größen aus verschiedenen Sportarten. Wer hat sich weiter vom Rest seiner Disziplin abgesetzt?',
 round:(i,r)=>'Runde '+i+' von '+N+' · '+r+' richtig',lead:'Vorsprung',yes:'Richtig!',no:'Leider nicht.',thin:'Hauchdünn.',
 gap:d=>'Abstand: '+d+' Punkte Vorsprung.',next:'Nächstes Duell',end:'Auswertung',again:'Freies Spiel',daily:'Duell des Tages',share:'Ergebnis teilen',copied:'Kopiert.',tomorrow:'Alle bekommen heute dieselben zehn Duelle, von klar bis hauchdünn. Morgen gibt es neue.',
 shT:(n,r)=>'AllTimePeak Duell Nr. '+n+': '+r+'/'+N,list:'Deine zehn Duelle',
 judge:[[9,'Weltklasse.'],[7,'Stark.'],[5,'Solide.'],[0,'Da geht noch was.']],
 dHow:'Vorsprung = Abstand zum Rest der Disziplin, wie im Bereich Sport. Im Topf: die ersten drei jeder Disziplin mit Vorsprung. Über Sportarten hinweg ist das ein Spiel, kein Urteil.',
 card:'Karte ansehen',
 tTi:'AllTimePeak.com – Zeitreise: Wer stand ganz oben?',tKick:'ZEITREISE · 1800 BIS 2026',tH1:y=>'Wer stand '+y+' ganz oben?',
 tSub:'Jahr wählen: die Sportlerinnen und Sportler mit dem größten Vorsprung, die in diesem Jahr aktiv waren, und wer sonst vorn lag.',
 year:'Jahr',play:'Abspielen',stop:'Anhalten',born:'Dein Jahr',tShare:'Jahr teilen',copied:'Kopiert.',tShT:(y,n)=>n?y+' stand '+n+' ganz oben. Und in deinem Jahr?':'Wer stand '+y+' ganz oben?',range:'Jeder Berg steht für die aktive Zeit einer Sportgröße. Je höher, desto größer der Vorsprung in der eigenen Disziplin. Über Sportarten hinweg ist das ein Bild, kein Urteil. Tippe auf ein Jahr.',
 none:'Kein Sport-Gipfel mit Jahresangabe in diesem Jahr.',also:'Außerdem in dieser Zeit',
 xEco:m=>'Wirtschaft: vorn ('+(m==='ppp'?'Kaufkraft':'Dollar')+')',xHist:'Geschichte',xBk:'Bücher: Einzelbuch der Epoche',xGm:'Videospiele: Spiel der Epoche',xQ:'Fragen: häufigstes Fragewort in Büchern',
 fn:{physics:'Physik',mathematics:'Mathematik',painting:'Malerei',breadth:'Universalgeister'},
 upto:'bis',from:'ab',cent:c=>c<0?(-c/100)+'. Jh. v. Chr.':(c/100+1)+'. Jh.',dec:',',
 more:'Mehr auf AllTimePeak.com',other:'Duell spielen',otherT:'Zeitreise'
},en:{
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',bk:'Books',gm:'Video games',imp:'Legal notice',dat:'Privacy',
 src:'Sources: the data of the sport, economy, history, books, video games and questions sections.',
 dTi:'AllTimePeak.com – Duel: who was further ahead?',dKick:n=>n?'DUEL OF THE DAY · NO. '+n:'FREE PLAY · 10 ROUNDS',dH1:'Who was further ahead?',
 dSub:'Two greats from different sports. Who pulled further away from the rest of their discipline?',
 round:(i,r)=>'Round '+i+' of '+N+' · '+r+' right',lead:'Lead',yes:'Right!',no:'Not quite.',thin:'Razor-thin.',
 gap:d=>'Gap: '+d+' points of lead.',next:'Next duel',end:'Result',again:'Free play',daily:'Duel of the day',share:'Share result',copied:'Copied.',tomorrow:'Everyone gets the same ten duels today, from clear to razor-thin. New ones tomorrow.',
 shT:(n,r)=>'AllTimePeak duel no. '+n+': '+r+'/'+N,list:'Your ten duels',
 judge:[[9,'World class.'],[7,'Strong.'],[5,'Solid.'],[0,'Room to grow.']],
 dHow:'Lead = distance to the rest of the discipline, as in the sport section. In the draw: the first three of every discipline with a lead. Across sports this is a game, not a verdict.',
 card:'View card',
 tTi:'AllTimePeak.com – Time travel: who was on top?',tKick:'TIME TRAVEL · 1800 TO 2026',tH1:y=>'Who was on top in '+y+'?',
 tSub:'Pick a year: the athletes with the biggest lead who were active that year, and who else was ahead.',
 year:'Year',play:'Play',stop:'Stop',born:'Your year',tShare:'Share this year',copied:'Copied.',tShT:(y,n)=>n?'In '+y+', '+n+' was on top. And in your year?':'Who was on top in '+y+'?',range:'Every mountain is the active time of one great. The higher it is, the bigger the lead in their own discipline. Across sports this is a picture, not a verdict. Tap a year.',
 none:'No sport peak with years in this year.',also:'Also at that time',
 xEco:m=>'Economy: in the lead ('+(m==='ppp'?'purchasing power':'dollars')+')',xHist:'History',xBk:'Books: single book of the era',xGm:'Video games: game of the era',xQ:'Questions: most frequent question word in books',
 fn:{physics:'Physics',mathematics:'Mathematics',painting:'Painting',breadth:'Universal minds'},
 upto:'to',from:'from',cent:c=>c<0?ord(-c/100)+' century BC':ord(c/100+1)+' century',dec:'.',
 more:'More on AllTimePeak.com',other:'Play the duel',otherT:'Time travel'
}};
const num=(x,s)=>Number(x).toFixed(s==null?2:s).replace('.',T[lang].dec);
const L=(en,de)=>lang==='de'?de:en;
const cardUrl=n=>'/sport/#a='+encodeURIComponent(n);
const span=(l,j,a=0,b=1)=>l.find(x=>(x[a]==null||x[a]<=j)&&(x[b]==null||j<=x[b]))||null;

/* ---------- duel ---------- */
// One set of ten a day, the same for everyone: the day number seeds the draw. Within the set from the clearest gap to the closest one.
const dayNo=()=>(d=>Math.round((Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())-Date.UTC(2026,11,23))/864e5)+1)(new Date());
let DAY=dayNo();
const seeded=n=>()=>{n=n+0x6D2B79F5|0;let x=Math.imul(n^n>>>15,1|n);x=x+Math.imul(x^x>>>7,61|x)^x;return((x^x>>>14)>>>0)/4294967296};
function pairs(rnd){const P=PLAY.duel,out=[],used=new Set();for(let v=0;out.length<N&&v<N*50;v++){const a=P[Math.floor(rnd()*P.length)],b=P[Math.floor(rnd()*P.length)];
 if(a[1]!==b[1]&&a[5]!==b[5]&&!used.has(a[0])&&!used.has(b[0])){used.add(a[0]).add(b[0]);out.push([a,b])}}
 return out.sort((x,y)=>Math.abs(y[0][5]-y[1][5])-Math.abs(x[0][5]-x[1][5]))}
let game=null;
const winner=([a,b])=>a[5]>b[5]?0:1,hits=g=>g.p.filter((w,i)=>w===winner(g.pairs[i])).length;
function newGame(day){let p=[];if(day)try{const o=JSON.parse(localStorage.getItem('atp-duel'));if(o&&o.n===DAY&&Array.isArray(o.p))p=o.p.slice(0,N).filter(w=>w===0||w===1)}catch(e){}
 game={day:day?DAY:0,pairs:pairs(day?seeded(DAY):Math.random),i:p.length,p,ans:null}}
const keep=()=>{if(game.day)try{localStorage.setItem('atp-duel',JSON.stringify({n:game.day,p:game.p}))}catch(e){}};
const marks=g=>`<div class="pl-dots" aria-hidden="true">${g.pairs.map((x,i)=>`<i class="${i<g.p.length?(g.p[i]===winner(x)?'ok':'no'):i===g.i?'now':''}"></i>`).join('')}</div>`;
function result(t,g){const r=hits(g),j=t.judge.find(([m])=>r>=m)[1];
 return `${marks(g)}<div class="pl-card pl-mid"><b class="pl-big">${r} / ${N}</b><p class="lead">${j}</p>
 ${g.day?`<button class="pl-btn on" data-act="share">${t.share}</button> `:''}<button class="pl-btn" data-act="again">${t.again}</button>${g.day?'':` <button class="pl-btn" data-act="daily">${t.daily}</button>`}
 <p class="pl-say" role="status"></p>${g.day?`<p>${t.tomorrow}</p>`:''}</div>
 <h2 class="pl-h">${t.list}</h2><div class="pl-list">${g.pairs.map((x,i)=>{const w=winner(x),side=k=>`<a class="${k===w?'w':''}" href="${cardUrl(x[k][0])}"><b>${esc(x[k][0])}</b><em>${num(x[k][5])}</em></a>`;
  return `<div class="pl-res"><i class="${g.p[i]===w?'ok':'no'}" role="img" aria-label="${g.p[i]===w?t.yes:t.no}"></i>${side(0)}${side(1)}</div>`}).join('')}</div>`}
function duel(t){
 if(!game)newGame(true);const g=game;
 if(g.i>=g.pairs.length)return result(t,g);
 const [a,b]=g.pairs[g.i],win=winner(g.pairs[g.i]),done=g.ans!=null;
 const side=(x,w)=>`<button class="pl-duel${done?(w===win?' win':' out'):''}${g.ans===w?' pick':''}" data-pick="${w}" ${done?'disabled':''}>
  <small>${esc(L(x[1],x[2])).toUpperCase()}</small><b>${esc(x[0])}</b><small>${esc(L(x[3],x[4]))}</small>
  ${done?`<strong>${num(x[5])}</strong><small>${t.lead}</small>`:''}</button>`;
 const d=Math.abs(a[5]-b[5]);
 return `<p class="kick pl-round">${t.round(g.i+1,hits(g))}</p>${marks(g)}<div class="pl-vs">${side(a,0)}<span>VS</span>${side(b,1)}</div>
 ${done?`<div class="pl-card pl-mid" aria-live="polite"><b class="${g.ans===win?'gold':''}">${g.ans===win?t.yes:t.no}${d<0.1?' '+t.thin:''}</b><p>${t.gap(num(d))}</p>
 <p class="pl-links"><a href="${cardUrl(a[0])}">${esc(a[0])}</a> · <a href="${cardUrl(b[0])}">${esc(b[0])}</a></p>
 <button class="pl-btn on" data-act="next">${g.i===N-1?t.end:t.next}</button></div>`:''}`}
function send(text,url){const say=m=>{const e=document.querySelector('.pl-say');if(e)e.textContent=m},copy=()=>{try{navigator.clipboard.writeText(text+'\n'+url).then(()=>say(T[lang].copied),()=>say(url))}catch(e){say(url)}};
 if(navigator.share)navigator.share({text,url}).catch(e=>{if(e&&e.name!=='AbortError')copy()});else copy()}
const shareDuel=()=>send(T[lang].shT(game.day,hits(game))+'\n'+game.pairs.map((x,i)=>game.p[i]===winner(x)?'🟨':'⬛').join(''),'https://alltimepeak.com/duel/');

/* ---------- time travel ---------- */
let year=1988;
try{const h=+location.hash.slice(1);if(h>=MIN&&h<=MAX)year=h}catch(e){}
const active=j=>PLAY.time.filter(z=>z[7]<=j&&j<=z[8]).sort((a,b)=>b[5]-a[5]);
// The range: one mountain per athlete, from first to last active year, as high as the lead. Drawn once; only classes change with the year.
let RW=760;const RH=280,RB=256,X=j=>(j-MIN)/(MAX-MIN)*RW;
function range(t){RW=Math.min(760,Math.max(280,innerWidth-40));const top=Math.max(...PLAY.time.map(z=>z[5])),P=PLAY.time.map((z,i)=>[z,i]).sort((a,b)=>b[0][5]-a[0][5]);
 const hill=([z,i])=>{const a=X(z[7])-3,b=X(z[8]+1)+3,h=RB-(RB-34)*z[5]/top,m=(a+b)/2,w=b-a,y=q=>(RB+(h-RB)*q).toFixed(1);
  return `<path data-i="${i}" d="M${a.toFixed(1)} ${RB}L${(a+w*.24).toFixed(1)} ${y(.46)}L${(a+w*.33).toFixed(1)} ${y(.5)}L${m.toFixed(1)} ${h.toFixed(1)}L${(a+w*.64).toFixed(1)} ${y(.62)}L${(a+w*.74).toFixed(1)} ${y(.5)}L${b.toFixed(1)} ${RB}Z"/>`};
 return `<svg class="pl-range" viewBox="0 0 ${RW} ${RH}" role="img" aria-label="${esc(t.range)}"><g>${P.map(hill).join('')}</g><g id="plOn"></g><line id="plL" y1="8" y2="${RB}"/>
 <text id="plN" y="20"></text>${[1800,1850,1900,1950,2000].map(y=>`<text class="ax" x="${X(y)}" y="${RH-4}" text-anchor="${y===MIN?'start':'middle'}">${y}</text>`).join('')}</svg>`}
function light(){const s=document.querySelector('.pl-range');if(!s)return;const on=active(year).slice(0,5),x=X(year+.5),n=$('plN'),l=$('plL'),best=on[0];
 l.setAttribute('x1',x);l.setAttribute('x2',x);n.textContent=best?best[0]:'';const left=x>RW/2;n.setAttribute('x',left?x-8:x+8);n.setAttribute('text-anchor',left?'end':'start');
 $('plOn').innerHTML=on.map(z=>s.querySelector('[data-i="'+PLAY.time.indexOf(z)+'"]')).map((p,i)=>`<path class="${i?'':'top'}" d="${p.getAttribute('d')}"/>`).join('')}
function timeBox(t){
 const j=year,K=PLAY.x,top=active(j).slice(0,5);
 const rows=top.length?top.map((x,r)=>`<a class="pl-row" href="${cardUrl(x[0])}"><span class="pl-nr${r?'':' gold'}">${r+1}</span><span class="pl-m"><b>${esc(x[0])}</b><small>${esc(L(x[1],x[2]))}, ${esc(L(x[3],x[4]))}</small></span><em>${num(x[5])}</em></a>`).join(''):`<p class="lead">${t.none}</p>`;
 const ex=[],m=j>=1990?'ppp':'usd',w=span(K.eco[m],j,2,3);if(w)ex.push([t.xEco(m),L(w[0],w[1])]);
 const c=Math.floor(j/100)*100;for(const f of ['physics','mathematics','painting','breadth']){const h=K.hist[f].find(y=>y[0]===c);if(h)ex.push([t.xHist+' · '+t.fn[f]+' · '+t.cent(c),L(h[1],h[2])])}
 // Werk der Epoche nur, wenn es im gewählten Jahr schon erschienen war (kein Pong 1925)
 const work=(l,k)=>{const w=span(l,j);if(w&&w[4]<=j)ex.push([k+' ('+(w[0]==null?t.upto+' '+w[1]:w[1]==null?t.from+' '+w[0]:w[0]+'–'+w[1])+')',L(w[3],w[2])+' · '+w[4]])};work(K.books,t.xBk);work(K.games,t.xGm);
 const q=span(K.quest[lang],j);if(q)ex.push([t.xQ,q[2]]);
 return `<div class="pl-list">${rows}</div>${ex.length?`<h2 class="pl-h">${t.also}</h2><div class="pl-card pl-kv">${ex.map(([k,v])=>`<div><span>${esc(k)}</span><b>${esc(v)}</b></div>`).join('')}</div>`:''}`}
function timeTravel(t){
 return `<div class="pl-year"><b class="pl-big" id="plY">${year}</b>${range(t)}<input type="range" id="plR" min="${MIN}" max="${MAX}" step="1" value="${year}" aria-label="${t.year}">
 <p class="pl-ctl"><button class="pl-btn" data-act="play" aria-pressed="false">${t.play}</button><label>${t.born} <input type="number" id="plI" inputmode="numeric" min="${MIN}" max="${MAX}" placeholder="${year}"></label><button class="pl-btn" data-act="year">${t.tShare}</button></p>
 <p class="pl-say" role="status"></p></div><div id="plBox">${timeBox(t)}</div>`}
let timer=0;
function go(j,from){const t=T[lang];if(!(j>=MIN&&j<=MAX)||j===year)return;year=j;$('plY').textContent=j;$('plH').textContent=t.tH1(j);if(from!=='plR')$('plR').value=j;if(from!=='plI')$('plI').value='';$('plI').placeholder=j;$('plBox').innerHTML=timeBox(t);light();
 if(from!=='film')try{history.replaceState(null,'','#'+j)}catch(x){}}
function film(on){const b=document.querySelector('[data-act="play"]');clearInterval(timer);timer=0;if(on){if(year>=MAX||year<1870)go(1870,'film');timer=setInterval(()=>{if(year>=MAX)film(false);else go(year+1,'film')},160)}
 if(b){b.textContent=on?T[lang].stop:T[lang].play;b.setAttribute('aria-pressed',on)}if(!on)try{history.replaceState(null,'','#'+year)}catch(x){}}

function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;
 const d=PAGE==='duel';document.title=d?t.dTi:t.tTi;
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☀':'☾';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('aBk').textContent=t.bk;$('aGm').textContent=t.gm;$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum':'/en/legal';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz':'/en/privacy';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap pl-hero"><p class="kick">${d?t.dKick((game||newGame(true)||game).day):t.tKick}</p><h1 id="plH">${d?t.dH1:t.tH1(year)}</h1><p class="sub">${d?t.dSub:t.tSub}</p></section>
 <section class="wrap pl" id="plMain">${d?duel(t):timeTravel(t)}</section>
 <section class="wrap pl pl-foot"><p class="lead">${d?t.dHow:t.range}</p><a class="pl-btn" href="${d?'/time-travel/':'/duel/'}">${d?t.otherT:t.other}</a></section>`;light()}
document.addEventListener('click',e=>{
 const p=e.target.closest('[data-pick]');if(p&&game&&game.ans==null){game.ans=+p.dataset.pick;game.p.push(game.ans);keep();$('plMain').innerHTML=duel(T[lang]);return}
 const act=e.target.closest('[data-act]');if(act){const k=act.dataset.act;if(k==='share')return shareDuel();if(k==='year')return send(T[lang].tShT(year,(active(year)[0]||[])[0]),'https://alltimepeak.com/time-travel/#'+year);if(k==='play')return film(!timer);
  if(k==='next'){game.i++;game.ans=null;$('plMain').innerHTML=duel(T[lang])}else{newGame(k==='daily');render()}const m=$('plMain');m.scrollIntoView({block:m.offsetHeight>document.documentElement.clientHeight-90?'start':'nearest'});return}
 const hill=e.target.closest('.pl-range');if(hill){const b=hill.getBoundingClientRect();film(false);go(Math.min(MAX,Math.max(MIN,Math.floor(MIN+(e.clientX-b.left)/b.width*(MAX-MIN)))));return}
 const l=e.target.closest('[data-l]');if(l){film(false);lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}const y=scrollY;render();scrollTo(0,y);return}
 if(e.target.closest('#th')){film(false);theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
document.addEventListener('input',e=>{const k=e.target.id;if(k==='plR'||k==='plI'){film(false);go(+e.target.value,k)}});
render();
// a duel page left open over midnight: the new ten, unless a set is half played
function roll(){const d=dayNo();if(d===DAY)return;DAY=d;if(PAGE==='duel'&&game&&game.day&&(!game.p.length||game.p.length>=game.pairs.length)){game=null;render()}}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)roll()});
addEventListener('pageshow',roll);addEventListener('focus',roll);(function tick(){setTimeout(()=>{roll();tick()},30000)})();
