/* Exports every coding exercise and build project so that test_exercises.py can check that solutions pass and starters fail. */
import { ALL } from '../app/content/questions.js'; import { BUILDS } from '../app/content/builds.js'; import fs from 'node:fs';
const ex = ALL.filter(q => q.t === 'code').map(({ id, title, starter, tests, sol }) => ({ id, title, starter, tests, sol }));
for (const b of BUILDS) b.stages.forEach((s, i) => ex.push({ id: `build-${b.id}-${i + 1}`, title: b.t + ': ' + s.t, starter: b.starter, tests: s.tests, sol: b.solution }));
fs.writeFileSync(new URL('./exercises.json', import.meta.url), JSON.stringify({ ex, bench: BUILDS.map(b => ({ id: b.id, code: b.solution + '\n' + b.bench })) }));
const seen = new Set(); for (const q of ALL) { if (seen.has(q.id)) throw new Error('duplicate ' + q.id); seen.add(q.id); if (q.t === 'num' && !isFinite(q.a)) throw new Error(q.id); if (q.t === 'mc' && new Set(q.o).size !== 4) throw new Error(q.id); }
console.log(ALL.length, 'questions;', Object.entries(ALL.reduce((a, q) => (a[q.t] = (a[q.t] || 0) + 1, a), {})).map(x => x.join(' ')).join(', '), ';', ex.length, 'programs to test');
