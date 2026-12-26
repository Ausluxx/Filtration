/* SVG plotting. One axis per chart, thin marks, hover readout. Series types: line, area, bar, dot, paths, vline, hline. */
import { esc, h } from './ui.js';
const col = c => typeof c === 'number' ? `var(--c${c})` : c || 'var(--c1)';
export const nice = (lo, hi, n = 5) => { const s = (hi - lo) / n, p = 10 ** Math.floor(Math.log10(s || 1)), k = [1, 2, 2.5, 5, 10].find(m => m * p >= s * 0.999) * p, out = []; for (let v = Math.ceil(lo / k - 1e-9) * k; v <= hi + k * 1e-9; v += k) out.push(Math.abs(v) < k * 1e-9 ? 0 : +v.toPrecision(12)); return out; };
const auto = v => { const a = Math.abs(v); return a >= 1e4 ? v.toLocaleString('en-US') : a >= 1e-3 || a === 0 ? String(+v.toPrecision(6)) : v.toExponential(0); };
const logT = (lo, hi) => { const o = []; for (let e = Math.floor(Math.log10(lo)); e <= Math.ceil(Math.log10(hi)); e++) for (const m of (Math.log10(hi / lo) > 2.5 ? [1] : [1, 2, 5])) { const v = m * 10 ** e; if (v >= lo * 0.999 && v <= hi * 1.001) o.push(v); } return o; };
const ext = (S, k) => { let a = Infinity, b = -Infinity; const eat = v => { if (isFinite(v) && v !== null) { if (v < a) a = v; if (v > b) b = v; } }; for (const s of S) { if (k === 'x') { if (s.x) for (const v of s.x) eat(v); } else { for (const q of ['y', 'y0', 'y1']) if (s[q]) for (const v of s[q]) eat(v); if (s.ys) for (const p of s.ys) for (const v of p) eat(v); if (s.t === 'bar') eat(0); if (s.t === 'hline' && s.fit) eat(s.at); } } return [a, b]; };
const all = new Set(), ro = new ResizeObserver(es => { for (const e of es) e.target._draw?.(); });
export function plot(el, spec) {
  el.classList.add('plot'); let S = spec; const head = h('div'), svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), tip = h('div.tip', { hidden: true }); el.replaceChildren(head, svg, tip);
  svg.setAttribute('role', 'img'); let sx, sy, ix, iy, M, W, H;
  const draw = () => {
    W = el.clientWidth; if (!W) return; H = S.h || 250; const X = S.x || {}, Y = S.y || {}, ser = S.s.filter(Boolean);
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.style.height = H + 'px'; svg.setAttribute('aria-label', (S.title || '') + '. ' + ser.filter(s => s.name).map(s => s.name).join(', '));
    const named = ser.filter(s => s.name && s.t !== 'vline' && s.t !== 'hline');
    head.innerHTML = (S.title ? `<h5>${esc(S.title)}</h5>` : '') + (named.length > 1 ? '<div class="key">' + named.map(s => `<span><i class="${s.t === 'dot' ? 'd' : s.t === 'area' ? 'a' : ''}" style="background:${col(s.c)}"></i>${esc(s.name)}</span>`).join('') + '</div>' : '') + (Y.label ? `<div class="yl">${esc(Y.label)}</div>` : '');
    let [x0, x1] = X.dom || ext(ser, 'x'), [y0, y1] = Y.dom || ext(ser, 'y'); if (!isFinite(y0)) { y0 = 0; y1 = 1; } if (!isFinite(x0)) { x0 = 0; x1 = 1; } if (y0 === y1) { y0 -= 0.5 * (Math.abs(y0) || 1); y1 += 0.5 * (Math.abs(y1) || 1); }
    if (!Y.dom) { if (Y.log) { y0 /= 1.2; y1 *= 1.2; } else { const p = (y1 - y0) * 0.05; if (!(y0 === 0 || Y.zero)) y0 -= p; y1 += p; } } if (Y.zero && y0 > 0) y0 = 0;
    const xt = X.ticks || (X.log ? logT(x0, x1) : nice(x0, x1, Math.max(3, Math.min(8, Math.floor(W / 90))))), yt = Y.ticks || (Y.log ? logT(y0, y1) : nice(y0, y1, 5)), xf = X.fmt || auto, yf = Y.fmt || auto;
    M = { l: Math.max(26, ...yt.map(v => yf(v).length * 7.1 + 10)), r: S.right || (ser.some(s => s.tag) ? 92 : 12), t: 8, b: X.label ? 42 : 24 };
    const lx = X.log ? Math.log : v => v, ly = Y.log ? Math.log : v => v; sx = v => M.l + (lx(v) - lx(x0)) / (lx(x1) - lx(x0)) * (W - M.l - M.r); sy = v => H - M.b - (ly(v) - ly(y0)) / (ly(y1) - ly(y0)) * (H - M.t - M.b); ix = p => { const u = lx(x0) + (p - M.l) / (W - M.l - M.r) * (lx(x1) - lx(x0)); return X.log ? Math.exp(u) : u; };
    const path = (x, y) => { let d = '', pen = 0; const n = x.length, st = Math.max(1, Math.floor(n / 1400)); for (let i = 0; i < n; i += st) { const v = y[i]; if (v == null || !isFinite(v) || (Y.log && v <= 0)) { pen = 0; continue; } d += (pen ? 'L' : 'M') + sx(x[i]).toFixed(1) + ' ' + sy(v).toFixed(1); pen = 1; } return d; };
    const id = el._id ||= 'c' + Math.random().toString(36).slice(2, 8); let g = `<defs><clipPath id="${id}"><rect x="${M.l}" y="${M.t - 4}" width="${W - M.l - M.r}" height="${H - M.t - M.b + 5}"/></clipPath></defs>`, over = '';
    for (const v of yt) g += `<line x1="${M.l}" x2="${W - M.r}" y1="${sy(v)}" y2="${sy(v)}" stroke="var(--rule)" stroke-width="${v === 0 ? 1.2 : 0.7}"/><text x="${M.l - 7}" y="${sy(v) + 4}" text-anchor="end">${esc(yf(v))}</text>`;
    let last = -99; for (const v of xt) { const p = sx(v), t = xf(v); if (p - last < t.length * 7 + 10) continue; last = p; g += `<text x="${p}" y="${H - M.b + 17}" text-anchor="middle">${esc(t)}</text>`; }
    if (X.label) g += `<text x="${W - M.r}" y="${H - 5}" text-anchor="end">${esc(X.label)}</text>`; g += `<g clip-path="url(#${id})">`;
    for (const s of ser) { const c = col(s.c), o = s.o ?? 1;
      if (s.t === 'area') { const f = s.x.map((x, i) => `${sx(x).toFixed(1)} ${sy(s.y1[i]).toFixed(1)}`), b = s.x.map((x, i) => `${sx(x).toFixed(1)} ${sy(s.y0 ? s.y0[i] : Math.max(0, y0)).toFixed(1)}`).reverse(); g += `<path d="M${f.join('L')}L${b.join('L')}Z" fill="${c}" opacity="${s.o ?? 0.16}"/>`; }
      else if (s.t === 'bar') { const bw = Math.max(1, (s.bw ? sx(s.x[0] + s.bw) - sx(s.x[0]) : (W - M.l - M.r) / s.x.length) - 2); s.x.forEach((x, i) => { const a = sy(s.y[i]), b = sy(Math.max(0, y0)); g += `<rect x="${sx(x) - bw / 2}" width="${bw}" y="${Math.min(a, b)}" height="${Math.max(0.5, Math.abs(a - b))}" fill="${s.cs ? col(s.cs[i]) : c}" opacity="${o}"/>`; }); }
      else if (s.t === 'dot') s.x.forEach((x, i) => { if (isFinite(s.y[i])) g += `<circle cx="${sx(x)}" cy="${sy(s.y[i])}" r="${s.r || 4}" fill="${c}" opacity="${o}" stroke="var(--bg)" stroke-width="${(s.r || 4) > 3 ? 1.5 : 0}"/>`; });
      else if (s.t === 'paths') for (const p of s.ys) g += `<path d="${path(s.x, p)}" fill="none" stroke="${c}" stroke-width="${s.w || 1}" opacity="${o}"/>`;
      else if (s.t === 'vline') { const p = sx(s.at); if (p >= M.l - 1 && p <= W - M.r + 1) { g += `<line x1="${p}" x2="${p}" y1="${M.t}" y2="${H - M.b}" stroke="${c}" stroke-width="1.5" stroke-dasharray="4 3"/>`; if (s.label) over += `<text x="${p + (p > W * 0.7 ? -6 : 6)}" y="${M.t + 10 + (s.dy || 0)}" text-anchor="${p > W * 0.7 ? 'end' : 'start'}" style="fill:var(--ink)">${esc(s.label)}</text>`; } }
      else if (s.t === 'hline') { g += `<line x1="${M.l}" x2="${W - M.r}" y1="${sy(s.at)}" y2="${sy(s.at)}" stroke="${c}" stroke-width="1.5" stroke-dasharray="4 3"/>`; if (s.label) over += `<text x="${s.left ? M.l + 4 : W - M.r - 4}" y="${sy(s.at) - 6}" text-anchor="${s.left ? 'start' : 'end'}" style="fill:var(--ink)">${esc(s.label)}</text>`; }
      else { g += `<path d="${path(s.x, s.y)}" fill="none" stroke="${c}" stroke-width="${s.w || 2}" opacity="${o}" ${s.dash ? `stroke-dasharray="${s.dash}"` : ''} stroke-linejoin="round"/>`; if (s.tag) { const i = s.x.length - 1; over += `<text x="${sx(s.x[i]) + 6}" y="${sy(s.y[i]) + 4}" style="fill:var(--ink)">${esc(s.tag)}</text>`; } } }
    svg.innerHTML = g + '</g>' + over + '<line class="x" y1="8" y2="0" stroke="var(--ink)" stroke-width="1" visibility="hidden"/>';
  };
  const hov = ser => ser.filter(s => s && s.name && s.x && s.y && s.t !== 'paths');
  svg.addEventListener('pointermove', e => { const H1 = hov(S.s); if (!H1.length || S.hover === false || !sx) return; const b = svg.getBoundingClientRect(), v = ix(e.clientX - b.left), near = a => { let k = 0, d = Infinity; for (let i = 0; i < a.length; i++) { const q = Math.abs(sx(a[i]) - (e.clientX - b.left)); if (q < d) { d = q; k = i; } } return k; }; if (e.clientX - b.left < M.l - 4) return tip.hidden = true;
    const i0 = near(H1[0].x), xv = H1[0].x[i0], xf = S.x?.fmt || auto, yf = S.y?.tip || S.y?.fmt || (q => auto(+q.toPrecision(4))); tip.innerHTML = (S.x?.label ? esc(S.x.label) + ' ' : '') + esc((S.x?.tip || xf)(typeof xv === 'number' ? +xv.toPrecision(5) : xv)) + H1.map(s => { const j = s.x === H1[0].x ? i0 : near(s.x); return isFinite(s.y[j]) && s.y[j] !== null ? `<br><i style="display:inline-block;width:8px;height:8px;background:${col(s.c)};margin-right:5px"></i>${H1.length > 1 ? esc(s.name) + ' ' : ''}${esc(yf(s.y[j]))}` : ''; }).join('');
    tip.hidden = false; const px = sx(xv), L = svg.querySelector('.x'); L.setAttribute('x1', px); L.setAttribute('x2', px); L.setAttribute('y2', H - M.b); L.setAttribute('visibility', 'visible'); const tw = tip.offsetWidth; tip.style.left = Math.max(0, Math.min(W - tw, px > W / 2 ? px - tw - 12 : px + 12)) + 'px'; tip.style.top = svg.offsetTop + 14 + 'px'; });
  svg.addEventListener('pointerleave', () => { tip.hidden = true; svg.querySelector('.x')?.setAttribute('visibility', 'hidden'); });
  el._draw = draw; ro.observe(el); draw(); return { set(s) { S = s; draw(); }, el };
}
export function hist(x, bins = 40, dom) { const lo = dom ? dom[0] : Math.min(...x), hi = dom ? dom[1] : Math.max(...x), w = (hi - lo) / bins, c = new Array(bins).fill(0); for (const v of x) { const i = Math.floor((v - lo) / w); if (i >= 0 && i < bins) c[i]++; else if (v === hi) c[bins - 1]++; } return { x: c.map((_, i) => lo + (i + 0.5) * w), y: c.map(n => n / x.length / w), bw: w, n: c }; }
/* controls: a slider with an exact number box beside it, selects, and buttons */
export function controls(el, defs, state, cb) {
  let raf = 0; const go = k => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => cb(k)); }; const sync = {};
  el.classList.add('ctl'); el.replaceChildren(...defs.map(d => {
    if (d.btn) { const b = h('button.btn.sm', { type: 'button' }, d.btn); b.onclick = () => { d.on(state); Object.values(sync).forEach(f => f()); go(); }; return b; }
    if (d.opts) { const s = h('select.in', {}, d.opts.map(([v, l]) => h('option', { value: v }, l))); s.value = state[d.k]; sync[d.k] = () => s.value = state[d.k]; s.onchange = () => { state[d.k] = typeof d.opts[0][0] === 'number' ? +s.value : s.value; go(d.k); }; return h('label', {}, d.label, s); }
    const show = v => d.pct ? +(v * 100).toFixed(3) : v, un = v => d.pct ? v / 100 : v, n = h('input.in', { type: 'number', min: show(d.min), max: show(d.max), step: 'any', 'aria-label': d.label }), r = h('input', { type: 'range', min: d.log ? Math.log(d.min) : d.min, max: d.log ? Math.log(d.max) : d.max, step: d.log ? 'any' : d.step, 'aria-label': d.label });
    const put = () => { n.value = +(+show(state[d.k])).toPrecision(5); r.value = d.log ? Math.log(state[d.k]) : state[d.k]; }; sync[d.k] = put; put();
    r.oninput = () => { let v = d.log ? Math.exp(+r.value) : +r.value; if (d.int) v = d.log ? Math.max(d.min, +v.toPrecision(2)) : v; if (d.int) v = Math.round(v); state[d.k] = v; n.value = show(+v.toPrecision(6)); go(d.k); }; n.onchange = () => { let v = un(+n.value); if (!isFinite(v)) return put(); v = Math.min(d.hard ?? d.max, Math.max(d.min, d.int ? Math.round(v) : v)); state[d.k] = v; put(); go(d.k); };
    return h('label', {}, d.label + (d.pct ? ' (%)' : ''), n, r);
  })); return { sync: () => Object.values(sync).forEach(f => f()) };
}
