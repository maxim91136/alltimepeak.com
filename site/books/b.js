/* global Q -- defined in b-data.js, loaded first */

'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',ec='2000',kind='single';
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const T={de:{
 ti:'AllTimePeak.com – Welches Buch stand vorn? Einzelbücher und Reihen in sieben Epochen',
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',bk:'Bücher',imp:'Impressum',dat:'Datenschutz',
 kick:'BÜCHER · EINZELBUCH UND REIHE · SIEBEN EPOCHEN',h1:'Welches Buch stand vorn?',
 sub:'Welches Buch ist am weitesten in die Sprachen der Welt gewandert, verglichen mit den Büchern seiner Zeit? Gemessen an der Zahl der Wikipedia-Sprachversionen, die einen Artikel über das Buch haben. Einzelbücher und Reihen stehen getrennt.',
 gapB:'Die größte Lücke: die Verkaufszahlen',gapP:'Wie oft ein Buch verkauft oder gelesen wurde, zählt niemand offen. Angaben wie „fünf Milliarden Bibeln“ sind Schätzungen von Verlagen und Listen. Darum stehen sie hier nicht als Ergebnis, und Übersetzungen ebenso wenig.',
 rH:'Sieger jeder Epoche',rL:'Oben das Einzelbuch, darunter die Reihe. Antippen zeigt die ganze Liste der Epoche.',sg:'Einzelbuch',sr:'Reihe',noS:'keine Reihe',
 eH:'Die Liste der Epoche',ahead:'Vorsprung auf Platz 2',only:'einziges Werk der Epoche in dieser Liste',
 views:['Einzelbücher','Reihen'],wp:'{n} Sprachen',vol:'{n} Bände',volOf:'Band von „{s}“',
 eN:'Wert: Zahl der Wikipedia-Sprachversionen mit einem Artikel über das Werk, Stand {d}. Jahr der Erstveröffentlichung; eine Reihe zählt ab ihrem ersten Band.',
 eSer:'Reihen: Werke, die in mehreren Bänden erschienen sind. Die Bände stehen zusätzlich einzeln bei den Einzelbüchern; die Reihe zählt nur ihren eigenen Artikel, nie die Summe der Bände.',
 tH:'Heute am weitesten bekannt',tL:'Über alle Zeiten, nur als Hintergrund: Ältere Bücher hatten mehr Zeit, in neue Sprachen zu wandern. Darum zählt oben nur der Vergleich innerhalb einer Epoche.',
 howH:'So wird gemessen',how:[
 '<b>Wert.</b> Wie viele Wikipedia-Sprachversionen haben einen Artikel über das Buch? Das misst, wie weit ein Buch heute in den Sprachen der Welt bekannt ist, nicht, wie oft es gelesen wurde. Gezählt werden nur Sprachausgaben der Wikipedia, nicht Wikiquote, Wikisource oder Commons.',
 '<b>Vorsprung.</b> Wie bei Sport und Geschichte zählt der Abstand zum Rest der eigenen Zeit: der Wert des ersten Buchs der Epoche geteilt durch den des zweiten.',
 '<b>Einzelbuch oder Reihe.</b> Zwei Listen, nie vermischt. Ein Einzelbuch ist ein Werk in einem Buch; Bibel und Koran gehören dazu, ihre Teile (Bücher der Bibel, Testamente, Suren) zählen nicht einzeln. Eine Reihe ist in mehreren Bänden erschienen; die Zahl der Bände steht dabei, nach dem Wikipedia-Artikel der Reihe.',
 '<b>Welche Werke.</b> Alle Werke in Wikidata, die als Buch, literarisches Werk, Schrift oder Reihe eingetragen sind und mindestens 40 Wikimedia-Seiten haben ({n} Werke, {f} Teile in ihr Gesamtwerk eingegliedert). Keine Bücher und darum draußen: einzelne Gedichte, Märchen und Kurzgeschichten, Gesetze, Verträge und Erklärungen, Lexika, Comics und Manga. Die Liste der ausgeschlossenen Einträge steht mit Grund in den offenen Daten.',
 '<b>Jahre.</b> Erstveröffentlichung laut Wikidata. Wo Wikidata kein Jahr hat oder das Jahr einer späteren Ausgabe angibt, steht ein festes Jahr mit Quelle in einer offenen Tabelle (etwa die Bibel: Kanon im 4. Jahrhundert). {o} Werke ohne Jahr bleiben ungewertet.',
 '<b>Regeln vorher.</b> Alles wurde vor dem Zählen festgelegt (RULES B1.0, 13.12.2026).'],
 limH:'Was das nicht zeigt',lim:['Verkaufszahlen und Leserzahlen. Es gibt sie nicht offen.','Übersetzungen. Es gibt keine vollständige offene Zählung über alle Bücher.','Wikipedia bevorzugt alte, religiöse und westliche Werke und Schullektüre. Neue Bücher hatten weniger Zeit. Der Vergleich innerhalb der Epoche mildert das, hebt es aber nicht auf.','Wikidata hat Lücken und Fehler. Gefundene Fehler bei Jahren sind offen korrigiert, andere können bleiben.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Wikidata (CC0), Wikipedia-Sprachversionen, Abruf 13.12.2026. Jahre und Bandzahlen ergänzt aus der Wikipedia (CC BY-SA). Regel: RULES B1.0.'},
 en:{
 ti:'AllTimePeak.com – Which book stood ahead? Single books and series in seven epochs',
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',bk:'Books',imp:'Legal notice',dat:'Privacy',
 kick:'BOOKS · SINGLE BOOK AND SERIES · SEVEN EPOCHS',h1:'Which book stood ahead?',
 sub:'Which book has travelled furthest into the languages of the world, compared with the books of its own time? Measured by the number of Wikipedia language editions with an article on it. Single books and series stand apart.',
 gapB:'The biggest gap: sales',gapP:'How often a book was sold or read is counted openly by nobody. Figures such as “five billion Bibles” are estimates by publishers and lists. So they do not appear here as a result, and neither do translations.',
 rH:'The leader of every epoch',rL:'Single book on top, series below. Tap to see the full list of the epoch.',sg:'Single book',sr:'Series',noS:'no series',
 eH:'The list of the epoch',ahead:'lead over number 2',only:'only work of the epoch in this list',
 views:['Single books','Series'],wp:'{n} languages',vol:'{n} volumes',volOf:'volume of “{s}”',
 eN:'Value: number of Wikipedia language editions with an article on the work, as of {d}. Year of first publication; a series counts from its first volume.',
 eSer:'Series: works published in several volumes. The volumes also appear one by one among the single books; the series counts only its own article, never the sum of its volumes.',
 tH:'Most widely known today',tL:'Across all times, as background only: older books have had more time to travel into new languages. That is why the comparison above stays within an epoch.',
 howH:'How it is measured',how:[
 '<b>Value.</b> How many Wikipedia language editions have an article on the book? This measures how widely a book is known in the languages of the world today, not how often it was read. Only Wikipedia language editions count, not Wikiquote, Wikisource or Commons.',
 '<b>Lead.</b> As in sport and history, what counts is the distance to the rest of its own time: the value of the epoch’s first book divided by that of the second.',
 '<b>Single book or series.</b> Two lists, never mixed. A single book is a work in one book; the Bible and the Quran are single books, and their parts (books of the Bible, testaments, surahs) are not counted on their own. A series was published in several volumes; its number of volumes is shown, as given in the series’ Wikipedia article.',
 '<b>Which works.</b> Every work in Wikidata entered as a book, literary work, writing or series with at least 40 Wikimedia pages ({n} works, {f} parts folded into their whole). Not books and therefore left out: single poems, fairy tales and short stories, laws, treaties and declarations, encyclopedias, comics and manga. The list of left-out entries, with reasons, is in the open data.',
 '<b>Years.</b> First publication according to Wikidata. Where Wikidata has no year or gives the year of a later edition, a fixed year with a source stands in an open table (such as the Bible: canon in the 4th century). {o} works without a year stay unranked.',
 '<b>Rules first.</b> Everything was fixed before counting (RULES B1.0, 13 Dec 2026).'],
 limH:'What this does not show',lim:['Sales and readers. They do not exist openly.','Translations. There is no complete open count across all books.','Wikipedia favours old, religious and Western works and school reading. New books have had less time. Comparing within an epoch softens this but does not remove it.','Wikidata has gaps and errors. Year errors found are corrected openly; others may remain.','A result is a model, not a proof.'],
 src:'Data: Wikidata (CC0), Wikipedia language editions, retrieved 13 Dec 2026. Years and volume counts added from Wikipedia (CC BY-SA). Rule: RULES B1.0.'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s};
const xr=(a,b)=>{const r=b>0?a/b:0;return r<1.005?'=':num(r,r<10?2:0).replace(/[.,]?0+$/,'')+'×'};
const EP=Object.keys(Q.e),L=()=>lang==='de'?0:1;
const tl=w=>w[1+L()],au=w=>w[5+L()];
const yr=(y,c)=>y==null?'':(c?(lang==='de'?'um ':'c. '):'')+(y<0?(lang==='de'?Math.abs(y)+' v. Chr.':Math.abs(y)+' BC'):String(y));
const epn=k=>{const [a,b]=Q.e[k];return a==null?(lang==='de'?'bis 499':'to 499'):b==null?(lang==='de'?'ab '+a:'from '+a):a+'–'+b};
function card(k){const t=T[lang],E=Q.ep[k],s=E.single,r=E.series;
 return `<button class="rc" data-ec="${k}" aria-pressed="${ec===k}"><p class="ey">${epn(k)}</p><p class="t1">${esc(tl(s[0]))}</p><p class="v">${s[1]?xr(s[0][4],s[1][4]):''} · ${fill(t.wp,{n:s[0][4]})}</p>
 <p class="t2${r.length?'':' no'}"><i>${t.sr}</i>${r.length?esc(tl(r[0]))+` <span class="meta">${fill(t.vol,{n:r[0][7]})}</span>`:t.noS}</p></button>`}
function bars(list){const t=T[lang],mx=list[0][4];return `<ol class="qb rk">${list.map((w,i)=>`<li class="${i?'':'f'}"><span class="r">${i+1}</span><div><div class="t"><span>${esc(tl(w))}${w[7]?`<span class="vb">${fill(t.vol,{n:w[7]})}</span>`:''} <span class="meta">· ${yr(w[3],w[9])}${au(w)?' · '+esc(au(w)):''}${w[8]?' · '+fill(t.volOf,{s:esc(w[8][L()])}):''}</span></span><span>${w[4]}</span></div><div class="st"><i style="width:${Math.max(.5,100*w[4]/mx).toFixed(1)}%"></i></div></div></li>`).join('')}</ol>`}
function epoch(){const t=T[lang],E=Q.ep[ec],l=E[kind];
 const head=l.length?`<div class="pair">${pc(t.sg,E.single)}${pc(t.sr,E.series)}</div>`:'';
 return head+`<div class="views" role="group">${t.views.map((x,i)=>`<button data-kind="${['single','series'][i]}" aria-pressed="${kind===['single','series'][i]}"${i&&!E.series.length?' disabled':''}>${x}</button>`).join('')}</div>
 ${l.length?`<div class="list">${bars(l)}</div>`:''}<p class="note">${fill(t.eN,{d:lang==='de'?'13.12.2026':'13 Dec 2026'})}${kind==='series'?' '+t.eSer:''}</p>`}
function pc(k,l){const t=T[lang];if(!l.length)return `<div class="lc gp"><p class="k">${k.toUpperCase()} · ${epn(ec)}</p><p class="big">–</p><p>${t.noS}</p></div>`;
 return `<div class="lc"><p class="k">${k.toUpperCase()} · ${epn(ec)}</p><p class="big">${esc(tl(l[0]))}</p><p>${fill(t.wp,{n:l[0][4]})}${l[0][7]?' · '+fill(t.vol,{n:l[0][7]}):''} · ${l[1]?`<b>${xr(l[0][4],l[1][4])}</b> ${lang==='de'?'vor':'ahead of'} „${esc(tl(l[1]))}“`:t.only}</p></div>`}
function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;document.title=t.ti;
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☾':'☀';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('aBk').textContent=t.bk;$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum.html':'/en/legal.html';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz.html':'/en/privacy.html';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap"><div class="pic"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p><div class="scene"></div></div>
 <div class="gap"><span class="q">?</span><b>${t.gapB}</b><p>${t.gapP}</p></div></section>
 <section id="sieger"><h2>${t.rH}</h2><p class="lead">${t.rL}</p><div class="ridge">${EP.map(card).join('')}</div></section>
 <section class="wrap" id="epoche"><h2>${t.eH}: ${epn(ec)}</h2>${epoch()}</section>
 <section class="wrap" id="heute"><h2>${t.tH}</h2><p class="lead">${t.tL}</p><div class="two"><div class="list"><p class="sk">${t.views[0]}</p>${bars(Q.top.single)}</div><div class="list"><p class="sk">${t.views[1]}</p>${bars(Q.top.series)}</div></div></section>
 <section class="wrap how"><h2>${t.howH}</h2><ul>${t.how.map(x=>`<li>${fill(x,{n:Q.n,f:Q.fold,o:Q.nod})}</li>`).join('')}</ul><h2 style="margin-top:40px">${t.limH}</h2><ul>${t.lim.map(x=>`<li>${x}</li>`).join('')}</ul></section>`}
document.addEventListener('click',e=>{const c=e.target.closest('[data-ec]');if(c){ec=c.dataset.ec;if(!Q.ep[ec][kind].length)kind='single';render();$('epoche').scrollIntoView({behavior:'smooth',block:'start'});return}
 const k=e.target.closest('[data-kind]');if(k){kind=k.dataset.kind;const y=scrollY;render();scrollTo(0,y);return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}const y=scrollY;render();scrollTo(0,y);return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
render();
