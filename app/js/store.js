/* Local-first persistence. Every record is a small document {t, v}: a time stamp and a value.
   1. IndexedDB in this browser is always the working copy (localStorage if IndexedDB is blocked).
   2. When the app is opened through the local server, every document is also written to userdata/docs/<key>.json on disk,
      so Firefox, Chrome and Edge on the same computer share one record. For each document the newest write wins. */
const mem = new Map(), subs = new Set(), timers = {}, busy = {}; let idb = null;
export const LOCAL = ['localhost', '127.0.0.1'].includes(location.hostname);
export const status = { local: 'none', disk: false, folder: '', err: '', persisted: false }, info = { pyodide: false };
const open = () => new Promise((ok, no) => { const r = indexedDB.open('filtration', 1); r.onupgradeneeded = () => r.result.createObjectStore('docs'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); setTimeout(() => no(new Error('timeout')), 4000); });
const fail = e => { status.err = e; tell(false); }, tell = ch => subs.forEach(f => f(ch));
function putLocal(k, d) {
  if (idb) try { const tx = idb.transaction('docs', 'readwrite'); tx.objectStore('docs').put(d, k); tx.onabort = () => fail(tx.error?.name === 'QuotaExceededError' ? 'This browser has run out of storage. Export a backup and delete old notebooks or datasets.' : 'The browser could not save: ' + tx.error?.message); return; } catch (e) { fail('The browser could not save: ' + e.message); }
  try { localStorage.setItem('filtration:' + k, JSON.stringify(d)); } catch { status.local = 'none'; }
}
export async function boot() {
  try { idb = await open(); await new Promise((ok, no) => { const c = idb.transaction('docs').objectStore('docs').openCursor(); c.onsuccess = () => { const q = c.result; if (!q) return ok(); mem.set(q.key, q.value); q.continue(); }; c.onerror = no; }); status.local = 'idb'; navigator.storage?.persist?.().then(p => status.persisted = p).catch(() => { }); }
  catch { idb = null; try { for (const k of Object.keys(localStorage)) if (k.startsWith('filtration:')) mem.set(k.slice(11), JSON.parse(localStorage[k])); localStorage.setItem('filtration:_', '{"t":0,"v":null}'); status.local = 'ls'; } catch { status.local = 'none'; } }
  if (LOCAL) await link();
}
async function link() {
  try {
    const i = await (await fetch('api/info')).json(); if (i.app !== 'filtration') return; info.server = true; info.pyodide = i.pyodide; if (!i.store) return; status.folder = i.folder; const disk = await (await fetch('api/docs')).json(); status.disk = true;
    for (const [k, d] of Object.entries(disk)) { if (!d || typeof d.t !== 'number') continue; const mine = mem.get(k); if (!mine || d.t > mine.t) { mem.set(k, d); putLocal(k, d); } else if (mine.t > d.t) push(k); }
    for (const k of mem.keys()) if (!disk[k] && k !== '_') push(k);
  } catch { /* any other web server: the browser copy is enough */ }
}
function push(k, wait = 900) {
  if (!status.disk) return; clearTimeout(timers[k]); timers[k] = setTimeout(async () => { delete timers[k]; if (busy[k]) return push(k, 200); busy[k] = 1;
    try { const r = await fetch('api/doc/' + k, { method: 'PUT', headers: { 'X-Filtration': '1', 'Content-Type': 'application/json' }, body: JSON.stringify(mem.get(k)) }); if (!r.ok) throw new Error('error ' + r.status); if (status.err.startsWith('Disk')) { status.err = ''; tell(false); } }
    catch { fail('Disk copy paused: the Filtration window was closed. Your work is still saved in this browser.'); push(k, 15000); } busy[k] = 0; }, wait);
}
/* leaving the page: send what is still waiting */
addEventListener('pagehide', () => { for (const k of Object.keys(timers)) { clearTimeout(timers[k]); const body = JSON.stringify(mem.get(k)); if (body.length < 60000) fetch('api/doc/' + k, { method: 'PUT', keepalive: true, headers: { 'X-Filtration': '1', 'Content-Type': 'application/json' }, body }).catch(() => { }); } });
/* two tabs open: keep them in step */
const chan = 'BroadcastChannel' in self ? new BroadcastChannel('filtration') : null; if (chan) chan.onmessage = ({ data: [k, d] }) => { const m = mem.get(k); if (!m || d.t > m.t) { mem.set(k, d); tell(true); } };
export const onSync = f => subs.add(f);
export const get = (k, d) => { const x = mem.get(k); return x && x.v != null ? x.v : d; };
export function set(k, v) { const d = { t: Math.max(Date.now(), (mem.get(k)?.t || 0) + 1), v }; mem.set(k, d); putLocal(k, d); push(k); chan?.postMessage([k, d]); return v; }
export const del = k => set(k, null);
export const list = p => [...mem].filter(([k, d]) => k.startsWith(p) && d.v != null).map(([k, d]) => ({ key: k, t: d.t, v: d.v })).sort((a, b) => b.t - a.t);
export const dump = () => ({ app: 'filtration', version: 2, exported: new Date().toISOString(), docs: Object.fromEntries([...mem].filter(([k]) => k !== '_')) });
export function restore(j) { if (j?.app !== 'filtration' || !j.docs) throw new Error('This is not a Filtration backup file.'); let n = 0; for (const [k, d] of Object.entries(j.docs)) if (/^[\w-]{1,100}$/.test(k) && d && typeof d.t === 'number' && (!mem.get(k) || mem.get(k).t < d.t)) { mem.set(k, d); putLocal(k, d); push(k); n++; } return n; }
export async function usage() { const kinds = { Notes: 'note-', Notebooks: 'nb-', Projects: 'proj-', Datasets: 'data-', Highlights: 'hl-' }, by = {}; let total = 0; for (const [k, d] of mem) { const n = JSON.stringify(d).length, g = Object.keys(kinds).find(x => k.startsWith(kinds[x])) || 'Progress, answers and revision'; by[g] = (by[g] || 0) + n; total += n; } const e = await navigator.storage?.estimate?.().catch(() => null); return { by, total, quota: e?.quota, used: e?.usage, persisted: await navigator.storage?.persisted?.().catch(() => false) }; }
export function save(filename, text, type = 'application/json') { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type })); a.download = filename; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); return true; }
