/* Small DOM helpers shared by every view. */
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export function h(tag, props = {}, ...kids) {
  const [t, ...cls] = tag.split('.'), e = document.createElement(t || 'div'); if (cls.length) e.className = cls.join(' ');
  for (const [k, v] of Object.entries(props || {})) { if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'html') e.innerHTML = v; else if (k in e && k !== 'list' && typeof v !== 'string') e[k] = v; else e.setAttribute(k, v === true ? '' : v); }
  for (const c of kids.flat(9)) if (c != null && c !== false) e.append(c.nodeType ? c : String(c));
  return e;
}
export const btn = (label, on, cls = '') => h('button' + (cls ? '.btn.' + cls.replace(/ /g, '.') : '.btn'), { type: 'button', onclick: on }, label);
export const f = (x, d = 2) => x == null || !isFinite(x) ? '–' : (Object.is(+x.toFixed(d), -0) ? 0 : x).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }).replace('-', '−');
export const pct = (x, d = 1) => x == null || !isFinite(x) ? '–' : f(x * 100, d) + '%';
/* percentages without false rounding on axes: 2.5% stays 2.5%, 3% stays 3% */
export const pa = x => pct(x, Math.abs(x * 100 - Math.round(x * 100)) < 1e-6 ? 0 : Math.abs(x * 1000 - Math.round(x * 1000)) < 1e-6 ? 1 : 2);
let tt; export function toast(m) { const t = $('#toast'); t.textContent = m; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), 2600); }
export const day = t => { const d = new Date(t), n = new Date(), k = Math.round((new Date(n.getFullYear(), n.getMonth(), n.getDate()) - new Date(d.getFullYear(), d.getMonth(), d.getDate())) / 864e5); return k === 0 ? 'today' : k === 1 ? 'yesterday' : k === -1 ? 'tomorrow' : k > 0 && k < 7 ? k + ' days ago' : k < 0 && k > -30 ? 'in ' + -k + ' days' : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' }); };
export const mins = s => s < 60 ? 'under a minute' : s < 3600 ? Math.round(s / 60) + ' min' : Math.floor(s / 3600) + ' h ' + Math.round(s % 3600 / 60) + ' min';
export const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
/* a two-step delete that needs no modal: first press arms the button, second one acts */
export function confirmBtn(label, on, cls = 'sm') { let armed = 0; const b = btn(label, () => { if (armed) { on(); return; } armed = 1; b.textContent = 'Press again to confirm'; setTimeout(() => { armed = 0; b.textContent = label; }, 3000); }, cls); return b; }
