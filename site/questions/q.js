/* global Q -- defined in q-data.js, loaded first */

'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',bc=null,cc=null;
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const T={de:{
 ti:'AllTimePeak.com – Welche Frage stand vorn? Fragen in Büchern, KI-Chats und Suche',
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',imp:'Impressum',dat:'Datenschutz',
 kick:'FRAGEN · DREI FENSTER',h1:'Welche Frage stand vorn?',
 sub:'Welche Frage hatte in ihrer Zeit den größten Vorsprung vor allen anderen? Gemessen wird, was Menschen aufgeschrieben haben, in drei Fenstern. Jedes steht für sich, nichts wird zusammengezählt.',
 gapB:'Die größte Lücke: das Gesprochene',gapP:'Die meisten Fragen fallen am Küchentisch, im Büro, im Bett und werden nirgends gespeichert. Ob „Was gibt’s zu essen?“ dort vorn liegt, kann niemand messen. Darum steht es hier nicht als Ergebnis.',
 w:[['Bücher','1800 bis 2019','#buecher'],['KI-Chats','2023 bis 2024','#chats'],['Websuche','2004 bis heute','#suche']],
 bH:'Bücher',bL:'Ganze Fragesätze aus ein bis drei Wörtern, je Epoche neu gesucht. Bücher sind meist Romane: Das ist Dialog, den Autoren schreiben, nicht Sprache von der Straße.',
 en:'Englische Bücher',de:'Deutsche Bücher',chEn:'Englisch',chDe:'Deutsch',
 lead:'Vorn {a} bis {b}',ahead:'Vorsprung auf Platz 2',streak:'Vorn in {k} von {n} Epochen seit 1800.',before:'Davor vorn: {q} ({a} bis {b}).',bN:'Werte: Vorkommen je Million Wortfolgen gleicher Länge, Schnitt der Jahre. „Is there objection?“ stammt aus gedruckten Parlamentsprotokollen, auch das sind Bücher im Korpus.',
 cH:'KI-Chats',cL:'Die erste Frage, mit der Menschen ein Gespräch mit einem Chatbot beginnen. Gezählt werden verschiedene Nutzer, nicht Nachrichten.',
 cK:'Erste Frage an die Maschine',users:'{n} Nutzer',small:'Auf Deutsch ist die Menge klein: {n} Nutzer mit einer kurzen Frage. Das Ergebnis ist darum wacklig.',
 cTot:'{q} verschiedene Fragen von {u} Nutzern. WildChat, April 2023 bis April 2024.',
 sH:'Websuche',sL:'Google zeigt keine Rangliste aller Suchen, nur das relative Interesse an Begriffen, die man vorgibt. Darum ist die Suche hier eine Gegenprobe: die Spitzenfragen aus Büchern und Chats und die Vermutung „Essen“ im direkten Vergleich.',
 sK:'Gegenprobe in der Suche',sN:'Relatives Interesse, Schnitt der Monate {a} bis {b}, weltweit. Der stärkste Begriff = 100. Google vergleicht höchstens fünf Begriffe auf einmal, darum steht die Vermutung in jeder Abfrage als Anker.',hyp:'Vermutung',fromB:'aus Büchern',fromC:'aus Chats',sNone:'Die Gegenprobe in der Websuche folgt.',
 howH:'So wird gemessen',how:[
 '<b>Vorsprung.</b> Wie bei Sport und Geschichte zählt der Abstand zum Rest der eigenen Zeit: der Wert der ersten Frage geteilt durch den der zweiten. Es gibt keine Liste über alle Zeiten.',
 '<b>Drei Fenster, nie addiert.</b> Bücher, Chats und Suche zählen verschiedene Menschen, Jahre und Arten zu schreiben. Jedes Fenster steht für sich.',
 '<b>Bücher.</b> Google Books Ngram, Korpus 2019. Eine Frage ist ein ganzer Satz aus ein bis drei Wörtern mit Fragezeichen. Längere Sätze wie „Wie spät ist es?“ sind im Korpus nicht als ganzer Satz zählbar (er endet bei fünf Bausteinen). Gesucht wird mit festen Fragewörtern, je Epoche neu. Wert: Anteil an allen Wortfolgen gleicher Länge, Schnitt der Jahre, je Million.',
 '<b>KI-Chats.</b> WildChat-1M (Allen Institute for AI): rund 838.000 echte Gespräche mit einem frei zugänglichen Chatbot. Gezählt wird die erste Nachricht, wenn sie eine Frage aus höchstens 12 Wörtern ist, und jeder Nutzer nur einmal.',
 '<b>Websuche.</b> Google Trends liefert nur relative Werte von 0 bis 100 für vorgegebene Begriffe. Geschlossene Schätzungen von Suchvolumen aus SEO-Werkzeugen werden nicht verwendet.',
 '<b>Regeln vorher.</b> Alles wurde vor dem Zählen festgelegt (RULES Q1.0, 13.12.2026). Auffrischung einmal im Jahr.'],
 limH:'Was das nicht zeigt',lim:['Das Gesprochene. Es ist der größte Teil aller Fragen und wird nirgends gespeichert.','Bücher sind gedruckte Sprache, vor allem Romane, und überwiegend aus Europa und Nordamerika.','Die Chat-Daten stammen von einem einzigen Dienst und vor allem von technisch interessierten Menschen. Sie sind nicht die Welt.','Suchmaschinen zeigen, was Menschen Maschinen fragen, nicht was sie Menschen fragen. Ein Suchbegriff wie „why not“ trifft auch Titel von Liedern oder Filmen.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Google Books Ngram Viewer (frei nutzbar mit Quellenangabe, books.google.com/ngrams), WildChat-1M (Allen Institute for AI, ODC-BY), Data source: Google Trends. Abruf 13.12.2026. Regeln: RULES Q1.0.'},
 en:{
 ti:'AllTimePeak.com – Which question stood ahead? Questions in books, AI chats and search',
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',imp:'Legal notice',dat:'Privacy',
 kick:'QUESTIONS · THREE WINDOWS',h1:'Which question stood ahead?',
 sub:'Which question pulled furthest ahead of all others in its time? What is measured is what people wrote down, in three windows. Each stands on its own; nothing is added up.',
 gapB:'The biggest gap: the spoken word',gapP:'Most questions are asked at the table, at work, at home, and are stored nowhere. Whether “What’s for dinner?” leads there, nobody can measure. So it does not appear here as a result.',
 w:[['Books','1800 to 2019','#buecher'],['AI chats','2023 to 2024','#chats'],['Web search','2004 to today','#suche']],
 bH:'Books',bL:'Whole question sentences of one to three words, searched again for every epoch. Books are mostly novels: this is dialogue written by authors, not speech from the street.',
 en:'English books',de:'German books',chEn:'English',chDe:'German',
 lead:'Ahead {a} to {b}',ahead:'lead over number 2',streak:'Ahead in {k} of {n} epochs since 1800.',before:'Ahead before: {q} ({a} to {b}).',bN:'Values: occurrences per million word sequences of the same length, mean of the years. “Is there objection?” comes from printed parliamentary records, which are books in the corpus too.',
 cH:'AI chats',cL:'The first question people open a conversation with a chatbot with. Distinct users are counted, not messages.',
 cK:'First question to the machine',users:'{n} users',small:'In German the sample is small: {n} users with a short question. The result is shaky.',
 cTot:'{q} distinct questions from {u} users. WildChat, April 2023 to April 2024.',
 sH:'Web search',sL:'Google shows no ranking of all searches, only the relative interest in terms one names. So search is a cross-check here: the leading questions from books and chats and the hypothesis “food” side by side.',
 sK:'Cross-check in search',sN:'Relative interest, mean of the months {a} to {b}, worldwide. Strongest term = 100. Google compares at most five terms at once, so the hypothesis is the anchor in every query.',hyp:'hypothesis',fromB:'from books',fromC:'from chats',sNone:'The cross-check in web search follows.',
 howH:'How it is measured',how:[
 '<b>Lead.</b> As in sport and history, what counts is the distance to the rest of its own time: the value of the first question divided by that of the second. There is no all-time list.',
 '<b>Three windows, never added.</b> Books, chats and search count different people, years and kinds of writing. Each window stands on its own.',
 '<b>Books.</b> Google Books Ngram, 2019 corpus. A question is a whole sentence of one to three words ending in a question mark. Longer sentences such as “What time is it?” cannot be counted as whole sentences (the corpus stops at five tokens). The search uses fixed question words, again for every epoch. Value: share of all word sequences of the same length, mean of the years, per million.',
 '<b>AI chats.</b> WildChat-1M (Allen Institute for AI): about 838,000 real conversations with a freely available chatbot. The first message counts if it is a question of at most 12 words, and each user only once.',
 '<b>Web search.</b> Google Trends gives only relative values from 0 to 100 for named terms. Closed estimates of search volume from SEO tools are not used.',
 '<b>Rules first.</b> Everything was fixed before counting (RULES Q1.0, 13 Dec 2026). Refreshed once a year.'],
 limH:'What this does not show',lim:['The spoken word. It is most of all questions and is stored nowhere.','Books are printed language, mostly novels, and mostly from Europe and North America.','The chat data come from a single service and mostly from technically minded people. They are not the world.','Search engines show what people ask machines, not what they ask each other. A term such as “why not” also matches titles of songs or films.','A result is a model, not a proof.'],
 src:'Data: Google Books Ngram Viewer (free to use with credit, books.google.com/ngrams), WildChat-1M (Allen Institute for AI, ODC-BY), Data source: Google Trends. Retrieved 13 Dec 2026. Rules: RULES Q1.0.'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s},
 int=n=>n.toLocaleString(lang==='de'?'de-DE':'en-GB'),cap=s=>s.charAt(0).toUpperCase()+s.slice(1);
const qs=s=>esc(s.replace(/ \?$/,'?'));
const ratio=(a,b)=>b>0?a/b:0,xr=(a,b)=>{const r=ratio(a,b);return r<1.01?'=':num(r,r<10?1:0)+'×'};
function bars(list,f,cls){const mx=list[0][1];return `<ol class="qb ${cls||''}">${list.map((r,i)=>`<li class="${i?'':'f'}">${cls==='rk'?`<span class="r">${i+1}</span>`:''}<div><div class="t"><span>${f(r[0])}</span><span>${r.v}</span></div><div class="st"><i style="width:${(100*r[1]/mx).toFixed(1)}%"></i></div></div></li>`).join('')}</ol>`}
function books(){const t=T[lang],B=Q.b[bc],E=Object.keys(Q.e),le=E[E.length-1],top=B[le][0][0],st=E.filter(e=>B[e][0][0]===top),pre=E.filter(e=>B[e][0][0]!==top);
 const L=E.map(e=>{const l=B[e];return `<div class="ep"><h3>${Q.e[e][0]}–${Q.e[e][1]}</h3><p class="lx">${qs(l[0][0])} · ${xr(l[0][1],l[1][1])}</p>${bars(l.map(r=>Object.assign([r[0],r[1]],{v:num(r[1],2)})),qs)}</div>`}).join('');
 const before=pre.length?' '+fill(t.before,{q:[...new Set(pre.map(e=>qs(B[e][0][0])))].join(', '),a:Q.e[pre[0]][0],b:Q.e[pre[pre.length-1]][1]}):'';
 return `<div class="views">${['en','de'].map(k=>`<button data-bc="${k}" aria-pressed="${bc===k}">${t[k]}</button>`).join('')}</div>
 <div class="lead2"><div class="lc"><p class="k">${fill(t.lead,{a:Q.e[le][0],b:Q.e[le][1]}).toUpperCase()}</p><p class="big">${qs(top)}</p><p>${fill(t.streak,{k:st.length,n:E.length})}${before}</p></div>
 <div class="lc"><p class="x">${xr(B[le][0][1],B[le][1][1])}<small>${t.ahead} (${qs(B[le][1][0])})</small></p></div></div>
 <div class="eps">${L}</div><p class="note">${bc==='en'?t.bN:t.bN.split('. ')[0]+'.'}</p>`}
function chats(){const t=T[lang],C=Q.c[cc],l=C.top;
 return `<div class="views"><button data-cc="en" aria-pressed="${cc==='en'}">${t.chEn}</button><button data-cc="de" aria-pressed="${cc==='de'}">${t.chDe}</button></div>
 <div class="lead2"><div class="lc"><p class="k">${t.cK.toUpperCase()}</p><p class="big">„${esc(cap(l[0][0]))}“</p><p>${fill(t.users,{n:int(l[0][1])})}</p></div>
 <div class="lc"><p class="x">${xr(l[0][1],l[1][1])}<small>${t.ahead} („${esc(cap(l[1][0]))}“)</small></p></div></div>
 <div class="list">${bars(l.map(r=>Object.assign([r[0],r[1]],{v:int(r[1])})),s=>esc(cap(s)),'rk')}</div>
 <p class="note">${fill(t.cTot,{q:int(C.q),u:int(C.u)})}${l[0][1]<50?' '+fill(t.small,{n:int(C.u)}):''}</p>`}
function search(){const t=T[lang],S=Q.s[lang]||Q.s.en;if(!S)return `<p class="note">${t.sNone}</p>`;const l=S.terms,mx=l[0][1],o={b:t.fromB,c:t.fromC,h:t.hyp};
 return `<div class="list">${bars(l.map(r=>Object.assign([r[0],100*r[1]/mx],{v:100*r[1]/mx<1?'<1':num(100*r[1]/mx,0)})),s=>{const r=l.find(x=>x[0]===s);return esc(s)+` <small style="color:var(--mute);font-weight:400">· ${o[r[2]]}</small>`},'rk')}</div>
 <p class="note">${fill(t.sN,{a:S.from,b:S.to})}</p>`}
function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;document.title=t.ti;
 if(!bc)bc=lang;if(!cc)cc=Q.c[lang]&&Q.c[lang].top[0][1]>=50?lang:'en';
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☾':'☀';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum.html':'/en/legal.html';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz.html':'/en/privacy.html';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p>
 <div class="gap"><span class="q">?</span><b>${t.gapB}</b><p>${t.gapP}</p></div>
 <div class="wins">${t.w.map((w,i)=>`<a href="${w[2]}"><span class="n">${i+1}</span><b>${w[0]}</b><span>${w[1]}</span></a>`).join('')}</div></section>
 <section class="wrap" id="buecher"><h2>${t.bH}</h2><p class="lead">${t.bL}</p>${books()}</section>
 <section class="wrap" id="chats"><h2>${t.cH}</h2><p class="lead">${t.cL}</p>${chats()}</section>
 <section class="wrap" id="suche"><h2>${t.sH}</h2><p class="lead">${t.sL}</p>${search()}</section>
 <section class="wrap how"><h2>${t.howH}</h2><ul>${t.how.map(x=>`<li>${x}</li>`).join('')}</ul><h2 style="margin-top:40px">${t.limH}</h2><ul>${t.lim.map(x=>`<li>${x}</li>`).join('')}</ul></section>`}
document.addEventListener('click',e=>{const b=e.target.closest('[data-bc]');if(b){bc=b.dataset.bc;const y=scrollY;render();scrollTo(0,y);return}
 const c=e.target.closest('[data-cc]');if(c){cc=c.dataset.cc;const y=scrollY;render();scrollTo(0,y);return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;bc=null;cc=null;try{localStorage.setItem('atp-lang',lang)}catch(x){}render();return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
render();
