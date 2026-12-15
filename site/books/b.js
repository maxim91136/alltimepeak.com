/* global Q -- defined in b-data.js, loaded first */

'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',ec='2000';
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const T={de:{
 ti:'AllTimePeak.com – Welches Buch stand vorn? Einzelbücher und Reihen in sieben Epochen',
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',bk:'Bücher',imp:'Impressum',dat:'Datenschutz',
 kick:'BÜCHER · TOP 10 · EINZELBUCH UND REIHE',h1:'Welches Buch stand vorn?',
 sub:'Welche Bücher sind am weitesten in die Sprachen der Welt gewandert? Gemessen an der Zahl der Wikipedia-Sprachversionen mit einem Artikel über das Buch. Erst die Top 10 aller Zeiten, darunter jede Epoche für sich.',
 gapB:'Verkäufe: nur als Randinfo',gapP:'Wie oft ein Buch verkauft oder gelesen wurde, zählt niemand offen. Wo ein Verlag selbst eine weltweite Zahl nennt, steht sie als Randinfo am Buch, mit Verlag und Stand, und ändert keinen Platz. Für alte Werke wie Bibel, Koran oder Don Quijote gibt es keine solche Zahl, viele wurden verschenkt. Angaben wie „fünf Milliarden Bibeln“ sind Schätzungen und stehen hier nicht.',sold:'verkauft',mio:'Mio.',over:'über',per:'laut',asof:'Stand',
 rH:'Nach Epochen',rL:'Wer stand in seiner Zeit vorn? Ältere Bücher hatten mehr Zeit, in neue Sprachen zu wandern. Darum hier jede Epoche für sich, die Top 5. Epoche antippen.',sg:'Einzelbuch',sr:'Reihe',noS:'keine Reihe',
 eH:'Rangliste der Epoche',top10:'Platz 1–{n}',lead1:'Vorsprung auf Platz 2',lead0:'Vorsprung',ahead:'Vorsprung auf Platz 2',only:'einziges Werk der Epoche in dieser Liste',
 views:['Einzelne Bücher','Ganze Reihen'],vh:['auch einzelne Bände einer Reihe','mit Zahl der Bände'],short:'Nur {n} {w} aus dieser Zeit haben {m} oder mehr Wikimedia-Seiten, darum weniger als {k}.',tie:'Ebenfalls {v} Sprachen: {s}.',wS:['Bücher','Reihen'],wp:'{n} Sprachen',vol:'{n} Bände',volOf:'Band von „{s}“',
 eN:'Wert: Zahl der Wikipedia-Sprachversionen mit einem Artikel über das Werk, Stand {d}. Jahr der Erstveröffentlichung; eine Reihe zählt ab ihrem ersten Band.',
 eSer:'Die Reihe zählt nur ihren eigenen Artikel, nie die Summe ihrer Bände.',
 tH:'Die Top 10 aller Zeiten',tL:'Alle Bücher nach der Zahl der Wikipedia-Sprachen. Einzelne Bücher und ganze Reihen stehen getrennt, nie gemischt. Ein Band einer Reihe (etwa der erste Harry Potter) steht als Buch links, die ganze Reihe rechts.',aLead:'Vorsprung von Platz 1 auf Platz 2',
 howH:'So wird gemessen',how:[
 '<b>Wert.</b> Wie viele Wikipedia-Sprachversionen haben einen Artikel über das Buch? Das misst, wie weit ein Buch heute in den Sprachen der Welt bekannt ist, nicht, wie oft es gelesen wurde. Gezählt werden nur Sprachausgaben der Wikipedia, nicht Wikiquote, Wikisource oder Commons.',
 '<b>Rangliste.</b> Oben alle Zeiten zusammen. Ältere Bücher hatten mehr Zeit, in neue Sprachen zu wandern. Darum steht darunter der Vergleich innerhalb jeder Epoche.','<b>Vorsprung.</b> Der Wert von Platz 1 geteilt durch den von Platz 2, in der Gesamtliste und je Epoche.',
 '<b>Einzelbuch oder Reihe.</b> Zwei Listen, nie vermischt. Ein Einzelbuch ist ein Werk in einem Buch; Bibel und Koran gehören dazu, ihre Teile (Bücher der Bibel, Testamente, Suren) zählen nicht einzeln. Eine Reihe ist in mehreren Bänden erschienen; die Zahl der Bände steht dabei, nach dem Wikipedia-Artikel der Reihe.',
 '<b>Welche Werke.</b> Alle Werke in Wikidata, die als Buch, literarisches Werk, Schrift oder Reihe eingetragen sind und mindestens 40 Wikimedia-Seiten haben ({n} Werke, {f} Teile in ihr Gesamtwerk eingegliedert). Keine Bücher und darum draußen: einzelne Gedichte, Märchen und Kurzgeschichten, Gesetze, Verträge und Erklärungen, Lexika, Comics und Manga. Die Liste der ausgeschlossenen Einträge steht mit Grund in den offenen Daten.',
 '<b>Jahre.</b> Erstveröffentlichung laut Wikidata. Wo Wikidata kein Jahr hat oder das Jahr einer späteren Ausgabe angibt, steht ein festes Jahr mit Quelle in einer offenen Tabelle (etwa die Bibel: Kanon im 4. Jahrhundert). {o} Werke ohne Jahr bleiben ungewertet.',
 '<b>Regeln vorher.</b> Alles wurde vor dem Zählen festgelegt (RULES B1.0, 13.12.2026).'],
 limH:'Was das nicht zeigt',lim:['Verkaufszahlen und Leserzahlen als Wertung. Es gibt sie nicht offen; Verlagsangaben stehen nur als Randinfo da, nicht unabhängig geprüft.','Übersetzungen. Es gibt keine vollständige offene Zählung über alle Bücher.','Wikipedia bevorzugt alte, religiöse und westliche Werke und Schullektüre. Neue Bücher hatten weniger Zeit. Der Vergleich innerhalb der Epoche mildert das, hebt es aber nicht auf.','Wikidata hat Lücken und Fehler. Gefundene Fehler bei Jahren sind offen korrigiert, andere können bleiben.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Wikidata (CC0), Wikipedia-Sprachversionen, Abruf 13.12.2026. Jahre und Bandzahlen ergänzt aus der Wikipedia (CC BY-SA). Regel: RULES B1.0.'},
 en:{
 ti:'AllTimePeak.com – Which book stood ahead? Single books and series in seven epochs',
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',bk:'Books',imp:'Legal notice',dat:'Privacy',
 kick:'BOOKS · SINGLE BOOK AND SERIES · SEVEN EPOCHS',h1:'Which book stood ahead?',
 sub:'Which books have travelled furthest into the languages of the world? Measured by the number of Wikipedia language editions with an article on the book. First the all-time top 10, below each epoch on its own.',
 gapB:'Sales: side information only',gapP:'How often a book was sold or read is counted openly by nobody. Where a publisher itself gives a worldwide figure, it appears as side information on the book, with publisher and date, and changes no place. Old works such as the Bible, the Quran or Don Quixote have no such figure; many were given away. Figures such as “five billion Bibles” are estimates and do not appear here.',sold:'sold',mio:'m',over:'over',per:'per',asof:'as of',
 rH:'By epoch',rL:'Who stood ahead in their time? Older books have had more time to travel into new languages. So here each epoch on its own, the top 5. Tap an epoch.',sg:'Single book',sr:'Series',noS:'no series',
 eH:'Ranking of the epoch',top10:'places 1–{n}',lead1:'lead over number 2',lead0:'lead',ahead:'lead over number 2',only:'only work of the epoch in this list',
 views:['Single books','Whole series'],vh:['also single volumes of a series','with number of volumes'],short:'Only {n} {w} from this time have {m} or more Wikimedia pages, so fewer than {k}.',tie:'Also {v} languages: {s}.',wS:['books','series'],wp:'{n} languages',vol:'{n} volumes',volOf:'volume of “{s}”',
 eN:'Value: number of Wikipedia language editions with an article on the work, as of {d}. Year of first publication; a series counts from its first volume.',
 eSer:'A series counts only its own article, never the sum of its volumes.',
 tH:'The all-time top 10',tL:'All books by number of Wikipedia languages. Single books and whole series stand apart, never mixed. A volume of a series (such as the first Harry Potter) stands as a book on the left, the whole series on the right.',aLead:'lead of number 1 over number 2',
 howH:'How it is measured',how:[
 '<b>Value.</b> How many Wikipedia language editions have an article on the book? This measures how widely a book is known in the languages of the world today, not how often it was read. Only Wikipedia language editions count, not Wikiquote, Wikisource or Commons.',
 '<b>Ranking.</b> At the top all times together. Older books have had more time to travel into new languages. That is why the comparison within each epoch stands below.','<b>Lead.</b> The value of number 1 divided by that of number 2, in the all-time list and per epoch.',
 '<b>Single book or series.</b> Two lists, never mixed. A single book is a work in one book; the Bible and the Quran are single books, and their parts (books of the Bible, testaments, surahs) are not counted on their own. A series was published in several volumes; its number of volumes is shown, as given in the series’ Wikipedia article.',
 '<b>Which works.</b> Every work in Wikidata entered as a book, literary work, writing or series with at least 40 Wikimedia pages ({n} works, {f} parts folded into their whole). Not books and therefore left out: single poems, fairy tales and short stories, laws, treaties and declarations, encyclopedias, comics and manga. The list of left-out entries, with reasons, is in the open data.',
 '<b>Years.</b> First publication according to Wikidata. Where Wikidata has no year or gives the year of a later edition, a fixed year with a source stands in an open table (such as the Bible: canon in the 4th century). {o} works without a year stay unranked.',
 '<b>Rules first.</b> Everything was fixed before counting (RULES B1.0, 13 Dec 2026).'],
 limH:'What this does not show',lim:['Sales and readers as a ranking. They do not exist openly; publisher figures appear only as side information, not independently checked.','Translations. There is no complete open count across all books.','Wikipedia favours old, religious and Western works and school reading. New books have had less time. Comparing within an epoch softens this but does not remove it.','Wikidata has gaps and errors. Year errors found are corrected openly; others may remain.','A result is a model, not a proof.'],
 src:'Data: Wikidata (CC0), Wikipedia language editions, retrieved 13 Dec 2026. Years and volume counts added from Wikipedia (CC BY-SA). Rule: RULES B1.0.'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s};
const xr=(a,b)=>{const r=b>0?a/b:0;return r<1.005?'=':num(r,r<10?2:0).replace(/[.,]?0+$/,'')+'×'};
const EP=Object.keys(Q.e),L=()=>lang==='de'?0:1;
const tl=w=>w[1+L()],au=w=>w[5+L()];
const yr=(y,c)=>y==null?'':(c?(lang==='de'?'um ':'c. '):'')+(y<0?(lang==='de'?Math.abs(y)+' v. Chr.':Math.abs(y)+' BC'):String(y));
const epn=k=>{const [a,b]=Q.e[k];return a==null?(lang==='de'?'bis 499':'to 499'):b==null?(lang==='de'?'ab '+a:'from '+a):a+'–'+b};
function sale(w){const t=T[lang],x=(Q.sales||{})[w[0]];if(!x)return '';const p=x[2].split('-');
 return `<p class="sa">${x[0]==='>'?t.over+' ':''}${x[1]} ${t.mio} ${t.sold} · ${t.per} <a href="${esc(x[5])}" rel="noopener">${esc(x[3])}</a>, ${t.asof} ${lang==='de'?p[1]+'/'+p[0]:p[0]+'-'+p[1]}</p>`}
const cut=(l,n)=>({l:l.slice(0,n),more:l.length>n?l.slice(n).filter(w=>w[4]===l[n-1][4]):[]});
const tie=c=>c.more.length?`<p class="short">${fill(T[lang].tie,{v:c.l[c.l.length-1][4],s:c.more.map(w=>esc(tl(w))).join(', ')})}</p>`:'';
function lst(l,i,n,ld){const t=T[lang],c=cut(l,n);return `<div class="list"><p class="sk">${t.views[i]}</p><p class="vh">${t.vh[i]}</p>${l.length?`<p class="ld">${ld}</p>`+bars(c.l)+tie(c):''}${l.length<n?`<p class="short">${l.length?fill(t.short,{n:l.length,w:t.wS[i],m:40,k:n}):t.noS}</p>`:''}</div>`}
function bars(list){const t=T[lang],mx=list[0][4];return `<ol class="qb rk">${list.map((w,i)=>`<li class="${i?'':'f'}"><span class="r">${list.findIndex(x=>x[4]===w[4])+1}</span><div><div class="t"><span>${esc(tl(w))}${w[7]?`<span class="vb">${fill(t.vol,{n:w[7]})}</span>`:''} <span class="meta">· ${yr(w[3],w[9])}${au(w)?' · '+esc(au(w)):''}${w[8]?' · '+fill(t.volOf,{s:esc(w[8][L()])}):''}</span></span><span>${w[4]}</span></div><div class="st"><i style="width:${Math.max(.5,100*w[4]/mx).toFixed(1)}%"></i></div>${sale(w)}</div></li>`).join('')}</ol>`}
function epoch(){const t=T[lang],E=Q.ep[ec];
 return `<div class="tabs" role="group">${EP.map(k=>`<button data-ec="${k}" aria-pressed="${ec===k}">${epn(k)}</button>`).join('')}</div>
 <div class="two eq">${[['single',0],['series',1]].map(([k,i])=>{const l=E[k];return lst(l,i,5,l[1]?`${t.lead1}: <b>${xr(l[0][4],l[1][4])}</b>`:t.only)}).join('')}</div>
 <p class="note">${fill(t.eN,{d:lang==='de'?'13.12.2026':'13 Dec 2026'})} ${t.eSer}</p>`}
function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;document.title=t.ti;
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☾':'☀';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('aBk').textContent=t.bk;$('aGm').textContent=lang==='de'?'Videospiele':'Video games';$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum.html':'/en/legal.html';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz.html':'/en/privacy.html';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap"><div class="pic"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p><div class="scene"></div></div></section>
 <section class="wrap" id="heute"><h2>${t.tH}</h2><p class="lead">${t.tL}</p><div class="two eq">${[['single',0],['series',1]].map(([k,i])=>{const l=Q.top[k];return lst(l,i,10,`${t.aLead}: <b>${xr(l[0][4],l[1][4])}</b>`)}).join('')}</div>
 <div class="gap" style="margin-top:34px"><span class="q">?</span><b>${t.gapB}</b><p>${t.gapP}</p></div></section>
 <section class="wrap" id="epoche"><h2>${t.rH}</h2><p class="lead">${t.rL}</p>${epoch()}</section>
 <section class="wrap how"><h2>${t.howH}</h2><ul>${t.how.map(x=>`<li>${fill(x,{n:Q.n,f:Q.fold,o:Q.nod})}</li>`).join('')}</ul><h2 style="margin-top:40px">${t.limH}</h2><ul>${t.lim.map(x=>`<li>${x}</li>`).join('')}</ul></section>`}
document.addEventListener('click',e=>{const c=e.target.closest('[data-ec]');if(c){ec=c.dataset.ec;render();return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}const y=scrollY;render();scrollTo(0,y);return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
render();
