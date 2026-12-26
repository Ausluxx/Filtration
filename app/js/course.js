/* What the learner has shown so far, and what should come next. */
import * as S from './store.js';
import * as A from './assess.js';
import { LESSONS, PATH, GOALS } from '../content/curriculum.js';
import { ALL } from '../content/questions.js';
export const lessonOf = Object.fromEntries(LESSONS.map(l => [l.id, l]));
const seen = id => S.get('progress', {}).lessons?.[id]?.seen?.length || 0;
/* a lesson counts as shown when its evidence is complete, or when a short check on it was passed */
export const checked = id => !!S.get('checked', {})[id]?.ok;
export const setChecked = (id, ok) => S.set('checked', { ...S.get('checked', {}), [id]: { ok, t: Date.now() } });
export const shown = id => A.mastery(id).done || checked(id);
export const missing = id => lessonOf[id].pre.filter(p => !shown(p));
export const state = id => A.mastery(id).done ? 'done' : checked(id) ? 'checked' : seen(id) || A.mastery(id).ok ? 'started' : missing(id).length ? 'later' : 'ready';
const closure = ids => { const out = new Set(), go = id => { if (!out.has(id)) { out.add(id); lessonOf[id].pre.forEach(go); } }; ids.forEach(go); return out; };
export const goal = () => GOALS.find(g => g.id === S.get('settings', {}).goal) || GOALS[0];
export const plan = (g = goal()) => { if (!g.to) return PATH; const c = closure(g.to); return PATH.filter(id => c.has(id)); };
/* share of the last ten answers in a lesson that were right */
export function recent(id) { const q = new Set(ALL.filter(x => x.lesson === id).map(x => x.id)), L = S.get('attempts', []).filter(a => q.has(a.q)).slice(-10); return { n: L.length, share: L.length ? L.reduce((s, a) => s + a.ok, 0) / L.length : 1 }; }
/* a lesson that goes badly, and a prerequisite that explains it */
export function foundation() {
  for (const id of [...PATH].reverse()) {
    const r = recent(id); if (r.n < 4 || r.share >= .6 || A.mastery(id).done) continue;
    const p = lessonOf[id].pre.map(x => [x, shown(x), recent(x).share]).filter(([, s, a]) => !s || a < .7).sort((a, b) => a[1] - b[1] || a[2] - b[2])[0];
    if (p) return { id: p[0], from: id };
  }
  return null;
}
export function recommend() {
  const P = S.get('progress', {}), pl = plan(), last = P.last?.id, f = foundation();
  if (f) return { id: f.id, kind: 'repair', why: `Fewer than six in ten of your recent answers in “${lessonOf[f.from].t}” were right, and it rests on this lesson.` };
  const failed = Object.entries(A.retests()).find(([, r]) => r.last < .75); if (failed && lessonOf[failed[0]]) return { id: failed[0], kind: 'repair', why: 'You finished this lesson, but the later retest went badly. Read its derivation again before you build on it.' };
  if (last && lessonOf[last] && state(last) === 'started') { const m = A.mastery(last); return { id: last, kind: 'continue', why: m.ok ? `You have solved ${m.ok} of its ${m.n} questions.` : 'You have read part of it. Its questions are still open.' }; }
  const next = pl.find(id => !shown(id) && !missing(id).length); if (!next) return { id: pl.at(-1), kind: 'finished', why: 'You have shown everything on this route. Choose another goal, or a research project.' };
  const needs = lessonOf[next].pre, for_ = pl.filter(x => lessonOf[x].pre.includes(next)).slice(0, 2).map(x => lessonOf[x].t);
  return { id: next, kind: 'next', why: (needs.length ? 'You have shown what it needs. ' : 'It needs nothing before it. ') + (for_.length ? `It opens the way to ${for_.join(' and ')}.` : '') };
}
addEventListener('progress', () => A.schedule(PATH));
