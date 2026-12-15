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
 dTi:'AllTimePeak.com – Duell: Wer lag weiter vorn?',dKick:'DUELL · 10 RUNDEN',dH1:'Wer lag weiter vorn?',
 dSub:'Zwei Größen aus verschiedenen Sportarten. Wer hat sich weiter vom Rest seiner Disziplin abgesetzt?',
 round:(i,r)=>'Runde '+i+' von '+N+' · '+r+' richtig',lead:'Vorsprung',yes:'Richtig!',no:'Leider nicht.',thin:'Hauchdünn.',
 gap:d=>'Abstand: '+d+' Punkte Vorsprung.',next:'Nächstes Duell',end:'Auswertung',res:r=>r+' von '+N+' richtig',again:'Nochmal',
 judge:[[9,'Weltklasse.'],[7,'Stark.'],[5,'Solide.'],[0,'Da geht noch was.']],
 dHow:'Vorsprung = Abstand zum Rest der Disziplin, wie im Bereich Sport. Im Topf: die ersten drei jeder Disziplin mit Vorsprung.',
 card:'Karte ansehen',
 tTi:'AllTimePeak.com – Zeitreise: Wer stand ganz oben?',tKick:'ZEITREISE · 1800 BIS 2026',tH1:y=>'Wer stand '+y+' ganz oben?',
 tSub:'Jahr wählen: die Sportlerinnen und Sportler mit dem größten Vorsprung, die in diesem Jahr aktiv waren, und wer sonst vorn lag.',
 year:'Jahr',none:'Kein Sport-Gipfel mit Jahresangabe in diesem Jahr.',also:'Außerdem in dieser Zeit',
 xEco:m=>'Wirtschaft: vorn ('+(m==='ppp'?'Kaufkraft':'Dollar')+')',xHist:'Geschichte',xBk:'Bücher: Einzelbuch der Epoche',xGm:'Videospiele: Spiel der Epoche',xQ:'Fragen: häufigstes Fragewort in Büchern',
 fn:{physics:'Physik',mathematics:'Mathematik',painting:'Malerei',breadth:'Universalgeister'},
 upto:'bis',from:'ab',cent:c=>c<0?(-c/100)+'. Jh. v. Chr.':(c/100+1)+'. Jh.',dec:',',
 more:'Mehr auf AllTimePeak.com',other:'Duell spielen',otherT:'Zeitreise'
},en:{
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',bk:'Books',gm:'Video games',imp:'Legal notice',dat:'Privacy',
 src:'Sources: the data of the sport, economy, history, books, video games and questions sections.',
 dTi:'AllTimePeak.com – Duel: who was further ahead?',dKick:'DUEL · 10 ROUNDS',dH1:'Who was further ahead?',
 dSub:'Two greats from different sports. Who pulled further away from the rest of their discipline?',
 round:(i,r)=>'Round '+i+' of '+N+' · '+r+' right',lead:'Lead',yes:'Right!',no:'Not quite.',thin:'Razor-thin.',
 gap:d=>'Gap: '+d+' points of lead.',next:'Next duel',end:'Result',res:r=>r+' of '+N+' right',again:'Play again',
 judge:[[9,'World class.'],[7,'Strong.'],[5,'Solid.'],[0,'Room to grow.']],
 dHow:'Lead = distance to the rest of the discipline, as in the sport section. In the pot: the first three of every discipline with a lead.',
 card:'View card',
 tTi:'AllTimePeak.com – Time travel: who was on top?',tKick:'TIME TRAVEL · 1800 TO 2026',tH1:y=>'Who was on top in '+y+'?',
 tSub:'Pick a year: the athletes with the biggest lead who were active that year, and who else was ahead.',
 year:'Year',none:'No sport peak with years in this year.',also:'Also at that time',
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
let game=null;
function newGame(){const P=PLAY.duel,out=[];for(let v=0;out.length<N&&v<N*50;v++){const a=P[Math.floor(Math.random()*P.length)],b=P[Math.floor(Math.random()*P.length)];if(a[1]!==b[1]&&a[5]!==b[5])out.push([a,b])}game={pairs:out,i:0,r:0,ans:null}}
function duel(t){
 if(!game)newGame();const g=game;
 if(g.i>=g.pairs.length){const j=t.judge.find(([m])=>g.r>=m)[1];
  return `<div class="pl-card pl-mid"><p class="kick">${t.end}</p><b class="pl-big">${g.r} / ${N}</b><p class="lead">${t.res(g.r)} · ${j}</p><button class="pl-btn on" data-act="again">${t.again}</button></div>`}
 const [a,b]=g.pairs[g.i],win=a[5]>b[5]?0:1,done=g.ans!=null;
 const side=(x,w)=>`<button class="pl-duel${done?(w===win?' win':' out'):''}${g.ans===w?' pick':''}" data-pick="${w}" ${done?'disabled':''}>
  <small>${esc(L(x[1],x[2])).toUpperCase()}</small><b>${esc(x[0])}</b><small>${esc(L(x[3],x[4]))}</small>
  ${done?`<strong>${num(x[5])}</strong><small>${t.lead}</small>`:''}</button>`;
 const d=Math.abs(a[5]-b[5]);
 return `<p class="kick pl-round">${t.round(g.i+1,g.r)}</p><div class="pl-vs">${side(a,0)}<span>VS</span>${side(b,1)}</div>
 ${done?`<div class="pl-card pl-mid" aria-live="polite"><b class="${g.ans===win?'gold':''}">${g.ans===win?t.yes:t.no}${d<0.1?' '+t.thin:''}</b><p>${t.gap(num(d))}</p>
 <p class="pl-links"><a href="${cardUrl(a[0])}">${esc(a[0])}</a> · <a href="${cardUrl(b[0])}">${esc(b[0])}</a></p>
 <button class="pl-btn on" data-act="next">${g.i===N-1?t.end:t.next}</button></div>`:''}`}

/* ---------- time travel ---------- */
let year=1988;
try{const h=+location.hash.slice(1);if(h>=MIN&&h<=MAX)year=h}catch(e){}
function timeBox(t){
 const j=year,X=PLAY.x,top=PLAY.time.filter(z=>z[7]<=j&&j<=z[8]).sort((a,b)=>b[5]-a[5]).slice(0,5);
 const rows=top.length?top.map((x,r)=>`<a class="pl-row" href="${cardUrl(x[0])}"><span class="pl-nr${r?'':' gold'}">${r+1}</span><span class="pl-m"><b>${esc(x[0])}</b><small>${esc(L(x[1],x[2]))}, ${esc(L(x[3],x[4]))}</small></span><em>${num(x[5])}</em></a>`).join(''):`<p class="lead">${t.none}</p>`;
 const ex=[],m=j>=1990?'ppp':'usd',w=span(X.eco[m],j,2,3);if(w)ex.push([t.xEco(m),L(w[0],w[1])]);
 const c=Math.floor(j/100)*100;for(const f of ['physics','mathematics','painting','breadth']){const h=X.hist[f].find(y=>y[0]===c);if(h)ex.push([t.xHist+' · '+t.fn[f]+' · '+t.cent(c),L(h[1],h[2])])}
 // Werk der Epoche nur, wenn es im gewählten Jahr schon erschienen war (kein Pong 1925)
 const work=(l,k)=>{const w=span(l,j);if(w&&w[4]<=j)ex.push([k+' ('+(w[0]==null?t.upto+' '+w[1]:w[1]==null?t.from+' '+w[0]:w[0]+'–'+w[1])+')',L(w[3],w[2])+' · '+w[4]])};work(X.books,t.xBk);work(X.games,t.xGm);
 const q=span(X.quest[lang],j);if(q)ex.push([t.xQ,q[2]]);
 return `<div class="pl-list">${rows}</div>${ex.length?`<h2 class="pl-h">${t.also}</h2><div class="pl-card pl-kv">${ex.map(([k,v])=>`<div><span>${esc(k)}</span><b>${esc(v)}</b></div>`).join('')}</div>`:''}`}
function timeTravel(t){
 return `<div class="pl-year"><b class="pl-big" id="plY">${year}</b><input type="range" id="plR" min="${MIN}" max="${MAX}" step="1" value="${year}" aria-label="${t.year}" style="--p:${((year-MIN)/(MAX-MIN)*100).toFixed(1)}%"><div class="pl-scale"><span>${MIN}</span><span>${MAX}</span></div></div><div id="plBox">${timeBox(t)}</div>`}

function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;
 const d=PAGE==='duel';document.title=d?t.dTi:t.tTi;
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☾':'☀';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('aBk').textContent=t.bk;$('aGm').textContent=t.gm;$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum.html':'/en/legal.html';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz.html':'/en/privacy.html';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap pl-hero"><p class="kick">${d?t.dKick:t.tKick}</p><h1 id="plH">${d?t.dH1:t.tH1(year)}</h1><p class="sub">${d?t.dSub:t.tSub}</p></section>
 <section class="wrap pl" id="plMain">${d?duel(t):timeTravel(t)}</section>
 <section class="wrap pl pl-foot">${d?`<p class="lead">${t.dHow}</p>`:''}<a class="pl-btn" href="${d?'/time-travel/':'/duel/'}">${d?t.otherT:t.other}</a></section>`}
document.addEventListener('click',e=>{
 const p=e.target.closest('[data-pick]');if(p&&game&&game.ans==null){const g=game,[a,b]=g.pairs[g.i],w=+p.dataset.pick;g.ans=w;if(w===(a[5]>b[5]?0:1))g.r++;$('plMain').innerHTML=duel(T[lang]);return}
 const act=e.target.closest('[data-act]');if(act){if(act.dataset.act==='next'){game.i++;game.ans=null}else newGame();$('plMain').innerHTML=duel(T[lang]);$('plMain').scrollIntoView({block:'nearest'});return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}const y=scrollY;render();scrollTo(0,y);return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
document.addEventListener('input',e=>{if(e.target.id!=='plR')return;const t=T[lang],j=+e.target.value;if(j===year)return;year=j;
 $('plY').textContent=j;$('plH').textContent=t.tH1(j);e.target.style.setProperty('--p',((j-MIN)/(MAX-MIN)*100).toFixed(1)+'%');$('plBox').innerHTML=timeBox(t);
 try{history.replaceState(null,'','#'+j)}catch(x){}});
render();
