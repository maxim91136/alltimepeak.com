// Duel of the day, time travel and the language switch of the sport pages, run in a minimal stand-in for the browser. Run: node --test
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = f => fs.readFileSync(new URL('../site/' + f, import.meta.url), 'utf8');

function browser(files, { page, hash = '', store = {}, date = '2026-12-24T10:00:00' } = {}) {
  const els = {}, on = {}, out = { shared: [], address: null };
  const el = () => ({ dataset: {}, style: { setProperty() {} }, attributes: {}, innerHTML: '', textContent: '', value: '', setAttribute(k, v) { this.attributes[k] = v }, getAttribute: () => 'M0 0', scrollIntoView() {}, querySelector: () => el(), getBoundingClientRect: () => ({ left: 0, width: 226 }) });
  const get = id => els[id] ??= el();
  class Fixed extends Date { constructor(...a) { if (a.length) super(...a); else super(out.now ?? date) } }
  const document = { body: { dataset: { page } }, documentElement: { dataset: {}, lang: 'de' }, getElementById: get, querySelectorAll: () => [], title: '',
    querySelector: s => s === '.pl-range' || s.startsWith('[data-act') || s === '.pl-say' ? get(s) : s.startsWith('link[') ? { href: 'https://alltimepeak.com/en/sport/tennis/' } : null, addEventListener: (k, f) => { (on[k] ??= []).push(f) } };
  const ctx = vm.createContext({ document, localStorage: { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v } }, location: { search: '', hash, href: '' }, navigator: { language: 'de-DE', share: async x => { out.shared.push(x) } },
    history: { replaceState: (a, b, u) => { out.address = u } }, innerWidth: 390, scrollY: 0, scrollTo() {}, URL, URLSearchParams, Date: Fixed, setInterval: f => { out.tick = f; return 1 }, setTimeout: f => { out.later = f; return 2 }, addEventListener() {}, clearInterval() { out.tick = null }, console });
  for (const f of files) vm.runInContext(read(f), ctx, { filename: new URL('../site/' + f, import.meta.url).pathname });
  const click = (selector, target = {}) => on.click.forEach(f => f({ target: { closest: s => s === selector ? { ...el(), ...target } : null } }));
  return { ctx, els, get, click, input: (id, value) => on.input.forEach(f => f({ target: { id, value } })), store, out, run: c => vm.runInContext(c, ctx), document };
}
const FILES = ['play-data.js', 'play.js'];

test('the ten duels of a day are the same for everyone, fair and ordered from clear to close', () => {
  const pairs = b => JSON.parse(b.run('JSON.stringify(game.pairs)'));
  const a = pairs(browser(FILES, { page: 'duel' })), b = pairs(browser(FILES, { page: 'duel', date: '2026-12-24T23:59:00' })), next = pairs(browser(FILES, { page: 'duel', date: '2026-12-25T00:01:00' }));
  assert.deepEqual(a, b);
  assert.notDeepEqual(a, next);
  assert.equal(a.length, 10);
  assert.equal(new Set(a.flat().map(x => x[0])).size, 20);
  const gaps = a.map(([x, y]) => Math.abs(x[5] - y[5]));
  assert.deepEqual(gaps, [...gaps].sort((x, y) => y - x));
  for (const [x, y] of a) { assert.notEqual(x[1], y[1]); assert.notEqual(x[5], y[5]) }
});

test('every day of three years gives ten full duels', () => {
  const b = browser(FILES, { page: 'duel' });
  assert.equal(b.run('Array.from({length:1100},(_,i)=>pairs(seeded(i+1)).length).every(n=>n===10)'), true);
});

test('a day is played to the end, kept in the browser and shared without naming anyone', () => {
  const b = browser(FILES, { page: 'duel' });
  for (let i = 0; i < 10; i++) { b.click('[data-pick]', { dataset: { pick: b.run('winner(game.pairs[game.i])') } }); b.click('[data-act]', { dataset: { act: 'next' } }) }
  assert.match(b.get('plMain').innerHTML, /10 \/ 10/);
  b.click('[data-act]', { dataset: { act: 'share' } });
  assert.equal(b.out.shared[0].text, 'AllTimePeak Duell Nr. 2: 10/10\n' + '🟨'.repeat(10));
  const again = browser(FILES, { page: 'duel', store: b.store });
  assert.match(again.get('m').innerHTML, /10 \/ 10/);
  const tomorrow = browser(FILES, { page: 'duel', store: b.store, date: '2026-12-25T10:00:00' });
  assert.equal(tomorrow.run('game.p.length'), 0);
  b.click('[data-act]', { dataset: { act: 'again' } });
  assert.equal(b.run('game.day'), 0);
  assert.match(b.get('m').innerHTML, /FREIES SPIEL/);
});

test('time travel: address, year field, mountain range and film', () => {
  const b = browser(FILES, { page: 'time', hash: '#1974' });
  assert.match(b.get('m').innerHTML, /Wer stand 1974 ganz oben\?/);
  assert.equal((b.get('m').innerHTML.match(/<path data-i=/g) || []).length, b.run('PLAY.time.length'));
  b.input('plI', '1999');
  assert.equal(b.get('plY').textContent, 1999);
  assert.equal(b.out.address, '#1999');
  b.input('plI', '19');
  assert.equal(b.get('plY').textContent, 1999);
  b.click('[data-act]', { dataset: { act: 'play' } });
  b.out.tick(); b.out.tick();
  assert.equal(b.get('plY').textContent, 2001);
  b.click('[data-act]', { dataset: { act: 'play' } });
  assert.equal(b.out.tick, null);
  assert.equal(b.out.address, '#2001');
  b.click('[data-act]', { dataset: { act: 'year' } });
  assert.equal(b.out.shared[0].url, 'https://alltimepeak.com/time-travel/#2001');
  b.click('[data-l]', { dataset: { l: 'en' } });
  assert.match(b.get('m').innerHTML, /Who was on top in 2001\?/);
});

test('sport page: theme and language switch', () => {
  const b = browser(['sport-page.js'], { store: { 'atp-theme': 'light' } });
  assert.equal(b.document.documentElement.dataset.theme, 'light');
  b.click('#th');
  assert.equal(b.store['atp-theme'], 'dark');
  b.click('[data-l]', { dataset: { l: 'en' } });
  assert.equal(b.store['atp-lang'], 'en');
  assert.equal(b.ctx.location.href, '/en/sport/tennis/');
});

test('a duel page left open over midnight moves to the new day, but not in the middle of a set', () => {
  const b = browser(FILES, { page: 'duel', date: '2026-12-24T23:59:00' });
  b.click('[data-pick]', { dataset: { pick: 0 } });
  b.out.now = '2026-12-25T00:01:00'; b.out.later();
  assert.equal(b.run('game.day'), 2);
  const fresh = browser(FILES, { page: 'duel', date: '2026-12-24T23:59:00' });
  fresh.out.now = '2026-12-25T00:01:00'; fresh.out.later();
  assert.equal(fresh.run('game.day'), 3);
});
