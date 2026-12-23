/* Pages of single sports (/sport/<sport>/ and /en/sport/<sport>/): theme and language switch. Everything else is plain HTML. */
'use strict';
(()=>{
 const root=document.documentElement,button=document.getElementById('th'),read=k=>{try{return localStorage.getItem(k)}catch(e){return null}},keep=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
 const theme=t=>{root.dataset.theme=t;button.textContent=t==='dark'?'☀':'☾'};
 theme(read('atp-theme')||'dark');
 document.addEventListener('click',e=>{
  if(e.target.closest('#th')){const t=root.dataset.theme==='dark'?'light':'dark';keep('atp-theme',t);theme(t);return}
  const b=e.target.closest('[data-l]');if(!b||b.dataset.l===root.lang)return;
  keep('atp-lang',b.dataset.l);location.href=new URL(document.querySelector(`link[hreflang="${b.dataset.l}"]`).href).pathname});
})();
