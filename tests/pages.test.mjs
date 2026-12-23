// Every page with its real frame and its real scripts in a small stand-in for the browser: draws in both languages, every button is pressed
// once, nothing throws, and no "undefined", "NaN" or raw placeholder reaches the reader. Run: node --test "tests/*.test.mjs"
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { seite, pause, lokalesFetch, Ereignis, WURZEL, taste } from './browser/page.mjs';

const PAGES = ['index.html', 'sport/index.html', 'economy/index.html', 'history/index.html', 'books/index.html', 'video-games/index.html', 'questions/index.html', 'time-travel/index.html', 'duel/index.html'];
const scripts = p => [...readFileSync(join(WURZEL, 'site', p), 'utf8').matchAll(/<script src="\/([^"?]+)[^"]*"/g)].map(m => m[1]).filter(f => f !== 'dl360.js' && f !== 'frisch.js');
const text = s => s.doc.body.textContent;
const clean = (s, where) => assert.doesNotMatch(text(s), /undefined|NaN|\[object|\{[a-z]\}/, where);

const [page, lang] = (process.env.ATP_PAGE || '').split(' ');
if (page) {
  test(page + ' ' + lang, async () => {
    const s = seite(page, { lang, fetch: lokalesFetch(), reduziert: true, tempo: 0, gespeichert: { 'atp-lang': lang } });
    const late = [];
    process.on('unhandledRejection', e => late.push(e));
    for (const f of scripts(page)) s.lade(f);
    await pause(20);
    assert.equal(s.doc.documentElement.lang, lang);
    assert.ok(s.doc.querySelector('h1').textContent.length > 5);
    clean(s, 'first view');
    // press every kind of button once per view, newest view first; links with an address inside the page are opened
    const seen = new Set();
    const key = e => e.localName + JSON.stringify([...e.attribute].filter(([k]) => k !== 'class' && k !== 'aria-pressed' && k !== 'aria-expanded'));
    for (let round = 0; round < 60; round++) {
      const next = [...s.doc.querySelectorAll('button'), ...s.doc.querySelectorAll('summary')].filter(e => !e.disabled && e.dataset.l === undefined && !seen.has(key(e)));
      if (!next.length) break;
      for (const e of next.slice(0, 12)) { seen.add(key(e)); if (e.isConnected) { e.click(); const d = e.closest('details'); if (d && e.localName === 'summary') { d.open = true; d.dispatchEvent(new Ereignis('toggle', { bubbles: false })) } } }
      await pause(1);
      clean(s, 'round ' + round);
    }
    for (const r of s.doc.querySelectorAll('input')) if (r.getAttribute('type') === 'range') { r.value = r.getAttribute('max'); r.dispatchEvent(new Ereignis('input', { bubbles: true })); await pause(1); clean(s, 'slider') }
    for (const r of s.doc.querySelectorAll('select')) { const o = r.querySelectorAll('option'); if (o.length) { r.value = o[o.length - 1].getAttribute('value') || ''; r.dispatchEvent(new Ereignis('change', { bubbles: true })); await pause(1); clean(s, 'select') } }
    for (const h of (page === 'sport/index.html' ? ['#s=Tennis', '#s=Boxing', '#a=Lionel%20Messi', '#a=Lionel%20Messi|Cristiano%20Ronaldo', '#r=Football', '#'] : [])) { s.ort.hash = h; await pause(5); clean(s, h) }
    taste(s, 'Escape');
    s.doc.querySelector('#th').click();
    const other = lang === 'de' ? 'en' : 'de';
    s.doc.querySelector(`[data-l=${other}]`).click();
    await pause(5);
    assert.equal(s.doc.documentElement.lang, other);
    clean(s, 'other language');
    assert.deepEqual(late, []);
    s.ende();
  });
} else {
  // every page needs a fresh global scope (classic scripts share their names), so each runs in a process of its own
  const { spawnSync } = await import('node:child_process');
  for (const p of PAGES) for (const l of ['de', 'en']) test(p + ' ' + l, { concurrency: false }, () => {
    const r = spawnSync(process.execPath, ['--test-reporter=tap', new URL(import.meta.url).pathname], { env: { ...process.env, ATP_PAGE: p + ' ' + l, NODE_TEST_CONTEXT: undefined }, encoding: 'utf8' });
    assert.equal(r.status, 0, (r.stdout || '').slice(0, 1500) + r.stderr.slice(0, 500));
  });
}
