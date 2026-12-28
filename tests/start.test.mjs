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
