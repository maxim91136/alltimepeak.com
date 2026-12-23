// Echte Seite im Browser-Ersatz: liest den Body einer Seite aus site/ (ohne Skripte), baut ihn in mini-dom auf
// und lädt dann die Skripte der Seite. So laufen die Browser-Skripte gegen ihr echtes Gerüst und ihre Abdeckung zählt.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';
import { dirname, join } from 'node:path';
import { umgebung, html, warten, Ereignis } from './mini-dom.mjs';

const ECHT = globalThis.setTimeout;
/** Echte Wartezeit (die Zeitgeber der Seite sind abgekoppelt und halten den Prozess nicht). */
export const pause = (ms = 0) => new Promise((r) => ECHT(r, ms));
export { warten, Ereignis };
export const WURZEL = join(dirname(fileURLToPath(import.meta.url)), '..', '..');

function koerper(pfad) {
  let t = readFileSync(join(WURZEL, 'site', pfad), 'utf8');
  t = t.replace(/<!--[\s\S]*?-->/g, '').replace(/<(script|style|noscript)[\s\S]*?<\/\1>/gi, '');
  const m = /<body[^>]*>([\s\S]*)<\/body>/i.exec(t);
  return (m ? m[1] : t).replace(/<!doctype[^>]*>/gi, '');
}

/** Baut die Umgebung für eine Seite auf. Optionen: lang, reduziert (weniger Bewegung), standalone, fetch, hash. */
export function seite(pfad, { lang = 'de', reduziert = false, standalone = false, fetch = null, hash = '', suche = '', tempo = 1, breit = false, gespeichert = {} } = {}) {
  const u = umgebung({ url: 'https://localhost/' + pfad.replace(/index\.html$/, '') + suche + hash, lang, fetch });
  const g = globalThis;
  const beobachter = [];
  const vorher = new Map();
  const setze = (k, v) => { vorher.set(k, Object.getOwnPropertyDescriptor(g, k)); Object.defineProperty(g, k, { value: v, configurable: true, writable: true }); };
  setze('matchMedia', (q) => ({ matches: /reduce/.test(q) ? reduziert : /standalone/.test(q) ? standalone : /min-width/.test(q) ? breit : false, media: q, addEventListener() {}, addListener() {} }));
  setze('MutationObserver', class { constructor(f) { this.f = f; beobachter.push(this); } observe(z, o) { this.ziel = z; this.o = o; } disconnect() {} });
  setze('Event', Ereignis);
  setze('CustomEvent', class extends Ereignis { constructor(t, o = {}) { super(t, { detail: o.detail }); } });
  setze('performance', { now: () => Date.now() });
  setze('requestAnimationFrame', (f) => globalThis.setTimeout(() => f(Date.now()), 16));
  setze('cancelAnimationFrame', (i) => clearTimeout(i));
  // Zeitgeber: nie den Prozess halten, am Ende alle löschen
  const zeit = [];
  const echtT = globalThis.setTimeout, echtI = globalThis.setInterval;
  setze('setTimeout', (f, ms, ...a) => { const t = echtT(f, ms * tempo, ...a); t.unref?.(); zeit.push(t); return t; });
  setze('setInterval', (f, ms, ...a) => { const t = echtI(f, ms * tempo, ...a); t.unref?.(); zeit.push(t); return t; });
  setze('getComputedStyle', () => ({ getPropertyValue: () => '', position: 'static', display: 'block' }));
  setze('innerWidth', 1400); setze('innerHeight', 900);
  const El = Object.getPrototypeOf(u.doc.createElement('div'));
  if (!El.mitHtml) {
    El.mitHtml = true;
    El.select = El.setSelectionRange = El.showModal = El.close = function () {};
    Object.defineProperty(El, 'innerText', { get() { return this.textContent; }, set(v) { this.textContent = v; }, configurable: true });
    Object.defineProperty(El, 'nodeName', { get() { return this.tagName; }, configurable: true });
    Object.defineProperty(El, 'offsetWidth', { get() { return 700; }, configurable: true });
    Object.defineProperty(El, 'clientWidth', { get() { return 700; }, configurable: true });
    Object.defineProperty(El, 'insertAdjacentHTML', { value(where, h) { const box = this.ownerDocument.createElement('div'); html(this.ownerDocument, String(h), box); const k = [...box.childNodes]; if (where === 'beforeend') this.append(...k); else if (where === 'afterbegin') this.prepend(...k); else if (where === 'afterend') this.after(...k); else this.before(...k); }, configurable: true });
    Object.defineProperty(El, 'innerHTML', { get() { return this._html || ''; }, set(h) { this.replaceChildren(); this._html = String(h); html(this.ownerDocument, String(h), this); }, configurable: true });
    El.getBoundingClientRect = function () { return breit ? { top: 100, left: 100, width: 800, height: 500, bottom: 600, right: 900 } : { top: 0, left: 0, width: 0, height: 0, bottom: 0, right: 0 }; };
    El.getContext = function () { return new Proxy({ createImageData: () => ({ data: new Uint8ClampedArray(16) }), measureText: () => ({ width: 10 }) }, { get: (o, k) => (k in o ? o[k] : () => {}), set: () => true }); };
    const klickAlt = El.click;
    El.click = function () { const ev = klickAlt.call(this); if (typeof this.onclick === 'function') this.onclick(ev); return ev; };
    const alt = El.focus; El.focus = function (o) { return alt.call(this); };
  }
  u.doc.documentElement.dataset.x = '';
  html(u.doc, koerper(pfad), u.doc.body);
  html(u.doc, (readFileSync(join(WURZEL, 'site', pfad), 'utf8').match(/<(?:meta|link) [^>]*>/g) || []).join(''), u.doc.head);
  const bt = /<body data-page="(\w+)"/.exec(readFileSync(join(WURZEL, 'site', pfad), 'utf8')); if (bt) u.doc.body.dataset.page = bt[1];
  for (const [k, v] of Object.entries(gespeichert)) u.speicher.set(k, v);
  // Wie im Browser: klassisches Skript im globalen Bereich (kein `module`, kein `require`). Der Dateiname sorgt dafür, dass die Abdeckung zählt.
  const lade = (datei) => { const f = join(WURZEL, 'site', datei); return vm.runInThisContext(readFileSync(f, 'utf8'), { filename: f }); };
  const ende = () => { for (const t of zeit) { clearTimeout(t); clearInterval(t); } for (const [k, d] of vorher) { if (d) Object.defineProperty(g, k, d); else delete g[k]; } };
  return { ...u, lade, ende, beobachter };
}

Ereignis.prototype.stopImmediatePropagation = function () { this._stop = true; };

/** fetch, das Dateien aus site/ liefert (nichts geht ins Netz); fehlende Dateien antworten mit 404. */
export function lokalesFetch(ausser = []) {
  return async (url) => {
    const rel = String(url).replace(/^\//, '').split('?')[0];
    try {
      if (ausser.includes(rel)) throw new Error('weg');
      const text = readFileSync(join(WURZEL, 'site', rel), 'utf8');
      return { ok: true, status: 200, json: async () => JSON.parse(text), text: async () => text };
    } catch { return { ok: false, status: 404, json: async () => null, text: async () => '' }; }
  };
}

export const taste = (s, key, extra = {}) => { const e = new Ereignis('keydown', { key, bubbles: true, ...extra }); e.target = s.doc.body; s.doc.dispatchEvent(e); return e; };
export const klick = (el) => el.click();
