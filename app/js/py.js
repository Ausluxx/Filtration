/* Main-thread side of the Python kernel: starts the worker on first use, routes messages, and can stop it by restarting. */
import { h, btn, toast } from './ui.js';
import * as S from './store.js';
const CDN = 'https://cdn.jsdelivr.net/pyodide/v0.29.5/full/'; let w = null, ready = null, n = 0, wait = new Map(); export const kernel = { state: 'off', version: '', subs: new Set() };
const state = (s, m = '') => { kernel.state = s; kernel.msg = m; kernel.subs.forEach(f => f()); };
export const sizeNote = () => S.info.pyodide ? 'Python is on this computer, so nothing is downloaded.' : 'The first run downloads Python (6 MB, and up to 40 MB more as cells import scientific packages). After that your browser keeps it.';
/* datasets: bundled ones are listed in data/index.json. Yours are stored with your work and override a bundled one of the same name. */
let idx; export const bundled = () => idx ||= fetch('data/index.json').then(r => r.json()).catch(() => []);
export const userData = () => S.list('data-').map(d => ({ name: d.key.slice(5), ...d.v }));
const cache = {}; export async function dataset(name) { const u = S.get('data-' + name); if (u) return u.csv; if (!(await bundled()).includes(name)) throw new Error(`The dataset “${name}” is not included in the online version for licence reasons. Import the data pack from your desktop copy on the Data page.`); return cache[name] ||= fetch('data/' + name + '.csv').then(r => { if (!r.ok) throw new Error('Could not load ' + name); return r.text(); }); }
const call = (cmd, a = {}, on = {}) => new Promise((ok, no) => { const id = ++n; wait.set(id, { ok, no, on }); w.postMessage({ id, cmd, ...a }); });
const allData = async () => { const f = {}; await Promise.all([...new Set([...await bundled(), ...userData().map(d => d.name)])].map(async d => f['/data/' + d + '.csv'] = await dataset(d))); return f; };
export function start() {
  return ready ||= (async () => {
    state('starting', 'Starting Python'); const files = await allData(), lib = await fetch('py/filtration.py'); if (!lib.ok) throw new Error('Could not load the filtration library'); files['/lib/filt/filtration.py'] = await lib.text();
    const base = S.info.pyodide ? new URL('vendor/pyodide/', location.href).href : CDN;
    w = new Worker('js/pyworker.js'); w.onmessage = ({ data: { id, type, data } }) => { const c = wait.get(id); if (!c) return; if (type === 'progress') { state(kernel.state === 'starting' ? 'starting' : 'busy', data); c.on.progress?.(data); } else if (type === 'out') c.on.out?.(data); else if (type === 'start') { state('busy'); c.on.start?.(); } else { wait.delete(id); type === 'done' ? c.ok(data) : c.no(new Error(data)); if (!wait.size) state('idle'); } };
    w.onerror = e => { const m = 'The Python worker could not start: ' + (e.message || 'blocked by the browser'); for (const c of wait.values()) c.no(new Error(m)); wait.clear(); ready = null; state('off'); };
    let r; try { r = await call('boot', { base, files }); } catch (e) { throw new Error(/importScripts|NetworkError|fetch|load/i.test(e.message) && !S.info.pyodide ? 'Python could not be downloaded. Check your internet connection. The desktop package includes Python and works offline.' : e.message); } kernel.version = r.python; state('idle');
  })().catch(e => { ready = null; w?.terminate(); w = null; wait.clear(); state('off'); throw e; });
}
export async function addDataset(name, csv, note = '') { S.set('data-' + name, { csv, note, rows: csv.trim().split('\n').length - 1 }); dispatchEvent(new CustomEvent('dataset', { detail: name })); if (ready) { await ready; await call('files', { files: { ['/data/' + name + '.csv']: csv } }); } }
export function stop() { w?.terminate(); w = null; ready = null; for (const c of wait.values()) c.no(new Error('Stopped. The kernel was restarted, so variables from earlier cells are gone: run those cells again.')); wait.clear(); state('off'); }
export const run = async (code, space, on) => { await start(); return call('run', { code, space }, on); };
export const grade = async (code, tests, on) => { await start(); return call('grade', { code, tests }, on); };

export function editor(host, value, opts = {}) {
  const cm = CodeMirror(host, { value, mode: 'python', indentUnit: 4, lineNumbers: true, matchBrackets: true, autoCloseBrackets: true, viewportMargin: Infinity, lineWrapping: false, inputStyle: 'contenteditable', extraKeys: { Tab: c => c.somethingSelected() ? c.indentSelection('add') : c.replaceSelection('    '), 'Shift-Tab': c => c.indentSelection('subtract'), 'Shift-Enter': () => opts.run?.(), 'Ctrl-Enter': () => opts.run?.(), 'Cmd-Enter': () => opts.run?.(), Esc: c => c.getInputField().blur(), 'Ctrl-/': 'toggleComment' } });
  cm.getInputField().setAttribute('aria-label', opts.label || 'Python code'); requestAnimationFrame(() => cm.refresh()); return cm;
}
/* only plain table markup from the user's own kernel is allowed into the page */
function table(html) { const d = new DOMParser().parseFromString(html, 'text/html'), t = d.querySelector('table'); if (!t) return h('pre', {}, d.body.textContent); const walk = n => { if (n.nodeType === 3) return n.textContent; const tag = n.tagName?.toLowerCase(); if (!['table', 'thead', 'tbody', 'tr', 'th', 'td'].includes(tag)) return n.textContent || ''; const e = h(tag, { colspan: n.getAttribute('colspan') }); n.childNodes.forEach(c => { if (c.nodeType === 1 || c.textContent.trim()) e.append(walk(c)); }); return e; }; return walk(t); }
export function paint(out, r) { if (r.html) out.append(table(r.html)); if (r.text) out.append(h('pre', {}, r.text)); (r.figs || []).forEach(b => out.append(h('img', { src: 'data:image/png;base64,' + b, alt: 'Plot produced by this cell' }))); if (r.error) out.append(h('pre.err', {}, r.error)); }
export async function execute(out, code, space, b) {
  out.replaceChildren(h('pre', {}, 'Queued…')); let pre = null, first = true; const clear = () => { if (first) { out.replaceChildren(); first = false; } }; const lab = b?.textContent; if (b) { b.textContent = 'Stop'; b.dataset.run = 1; }
  try { const r = await run(code, space, { progress: m => { if (first) out.replaceChildren(h('pre', {}, m + '…')); }, start: clear, out: s => { clear(); if (!pre) out.append(pre = h('pre')); pre.textContent = (pre.textContent + s).slice(-20000); } }); clear(); paint(out, r); return r; }
  catch (e) { out.replaceChildren(h('pre.err', {}, e.message)); return { error: e.message }; } finally { if (b) { b.textContent = lab; delete b.dataset.run; } }
}
/* a runnable cell inside a lesson: cells on one page share variables, in the order you run them */
export function hydrateCells(root, space, onCode) {
  const cells = [...root.querySelectorAll('[data-py]')]; cells.forEach((el, i) => {
    const src = el.querySelector('textarea').value, out = h('div.out'), host = h('div'); let cm; const go = () => runB.dataset.run ? stop() : execute(out, cm.getValue(), space, runB); const runB = btn('Run', go, 'sm');
    const upto = i ? btn('Run all above', async () => { for (const c of cells.slice(0, i)) await c._run(); }, 'sm') : null;
    el.replaceChildren(h('header', {}, h('span', {}, el.dataset.title || 'Python'), upto, btn('Reset', () => cm.setValue(src), 'sm'), runB), host, out); cm = editor(host, src, { run: go }); el._run = () => execute(out, cm.getValue(), space, runB); el._cm = cm;
  }); return cells;
}
