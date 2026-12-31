// The question on the start page (RULES S1.0): every number is the one of its list, the answer is first and alone, and for a
// sport it stays first under every setting of the console. Run: node --test "tests/*.test.mjs"
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const rd = f => readFileSync(new URL('../site/' + f, import.meta.url), 'utf8');
const H = JSON.parse(rd('hub.js').match(/H=(\{.*?\});\n/s)[1]);
const app = rd('app.js'), ctx = vm.createContext({});
vm.runInContext(rd('data.js'), ctx);
vm.runInContext(app.slice(app.indexOf('const ident='), app.indexOf('function throne(')), ctx);

test('ten lists, the answer is first and alone', () => {
  assert.equal(H.quiz.length, 10);
  for (const q of H.quiz) for (const lang of ['de', 'en']) {
    const v = q[lang].v || q.v;
    assert.ok(v.length >= 5 && v[0] > v[1], q.k + ' ' + lang);
    assert.deepEqual([...v].sort((a, b) => b - a), v, q.k);
    assert.equal(new Set(q[lang].names).size, 3, q.k);
  }
});

test('sport: values of the main list, first place stable under every setting', () => {
  for (const q of H.quiz.filter(q => q.field)) {
    const r = vm.runInContext(`(()=>{const e=DATA.flatMap(x=>x.fields).find(x=>x.f===${JSON.stringify(q.field)});
      return {d:[...e.v[0].d].sort((a,b)=>b[1]-a[1]).slice(0,10),lead:e.top[0][0],tie:!!e.tie,first:variants(e).every(x=>x.r[0][0]===e.top[0][0])}})()`, ctx);
    assert.equal(q.de.names[0], r.lead, q.field);
    assert.equal(JSON.stringify(q.v), JSON.stringify(r.d.map(x => x[1])), q.field);
    assert.ok(!r.tie && r.first, q.field + ': first place is not stable');
  }
});

// the whole page script in a minimal stand-in for the browser, with a clock that can be moved
function page(date) {
  const els = {}, on = {}, clock = { now: date };
  const el = () => ({ dataset: {}, innerHTML: '', textContent: '', setAttribute() {} });
  const add = (k, f) => { (on[k] ??= []).push(f) };
  class Clock extends Date { constructor(...a) { if (a.length) super(...a); else super(clock.now) } }
  const c = vm.createContext({ document: { hidden: false, documentElement: el(), getElementById: id => els[id] ??= el(), querySelector: el, querySelectorAll: () => [], addEventListener: add },
    addEventListener: add, setInterval: f => { clock.tick = f }, localStorage: { getItem: () => null, setItem() {} }, location: { search: '', hash: '' }, navigator: { language: 'de' }, URLSearchParams, Date: Clock });
  vm.runInContext(rd('hub.js'), c);
  const click = (sel, data) => on.click.forEach(f => f({ target: { closest: s => s === sel ? { dataset: data } : null } }));
  return { clock, on, html: () => els.qz.innerHTML, run: s => vm.runInContext(s, c), lang: l => click('[data-l]', { l }), pick: n => click('[data-pick]', { pick: n }), theme: () => click('#th', {}) };
}

test('the verdict survives a change of language, right or wrong, on all ten days', () => {
  for (let day = 0; day < 10; day++) for (const [from, to] of [['de', 'en'], ['en', 'de']]) for (let i = 0; i < 3; i++) {
    const p = page(new Date(2026, 11, 28 + day, 12).getTime());
    p.lang(from);
    p.pick(p.run(`Q.${from}.names[${i}]`));
    const right = () => /<h1>(Richtig\.|Right\.)<\/h1>/.test(p.html());
    assert.equal(right(), i === 0, `${day} ${from} ${i}`);
    p.lang(to);
    assert.equal(right(), i === 0, `${day} ${from}>${to} ${i}`);
    assert.equal(p.run('pick'), p.run(`Q.${to}.names[${i}]`));
  }
});

test('a window left open over midnight brings the new question', () => {
  const nudges = [p => p.clock.tick(), p => p.on.visibilitychange.forEach(f => f()), p => p.on.focus.forEach(f => f()), p => p.lang('en'), p => p.theme()];
  for (const nudge of nudges) {
    const p = page(new Date(2026, 11, 28, 23, 59).getTime());
    p.pick('Michael Phelps');
    p.clock.now = new Date(2026, 11, 29, 0, 1).getTime();
    nudge(p);
    assert.equal(p.run('Q.k'), 'games');
    assert.equal(p.run('pick'), null);
    assert.match(p.html(), /data-pick="Minecraft"/);
  }
  const p = page(new Date(2026, 11, 28, 23, 59).getTime());
  p.clock.now = new Date(2026, 11, 29, 0, 1).getTime();
  p.pick('Michael Phelps');   // a tap on yesterday's names only shows today's question
  assert.equal(p.run('pick'), null);
  assert.match(p.html(), /data-pick="Minecraft"/);
});
