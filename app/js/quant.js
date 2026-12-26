/* Numerical core for the laboratories. Plain functions, no DOM. Cross-checked against app/py/filtration.py by tests/test_js.mjs.
   Conventions match the Python library: continuous compounding, annual volatility, time in years. */

export const range = (a, b, n) => Array.from({ length: n }, (_, i) => a + (b - a) * i / (n - 1));
export const sum = a => a.reduce((s, x) => s + x, 0);
export const mean = a => sum(a) / a.length;
export const variance = (a, dd = 1) => { const m = mean(a); let s = 0; for (const x of a) s += (x - m) ** 2; return s / (a.length - dd); };
export const std = (a, dd = 1) => Math.sqrt(variance(a, dd));
export const quantile = (a, p) => { const s = Float64Array.from(a).sort(); const h = (s.length - 1) * p, i = Math.floor(h); return s[i] + (h - i) * ((s[i + 1] ?? s[i]) - s[i]); };
export function moments(a) { const m = mean(a), v = variance(a, 0); let s = 0, k = 0; for (const x of a) { s += (x - m) ** 3; k += (x - m) ** 4; } return { mean: m, sd: Math.sqrt(v), skew: s / a.length / v ** 1.5, kurt: k / a.length / v ** 2 - 3 }; }
export const autocorr = (a, n) => { const m = mean(a), d = a.map(x => x - m), v = sum(d.map(x => x * x)); return range(0, n, n + 1).map(k => { let s = 0; for (let i = k; i < d.length; i++) s += d[i] * d[i - k]; return s / v; }); };

/* ---- normal distribution: Hart/West rational approximation, about 1e-15 absolute */
export const phi = x => Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI);
export function Phi(x) {
  const z = Math.abs(x); let c;
  if (z > 37) c = 0;
  else {
    const e = Math.exp(-z * z / 2);
    if (z < 7.07106781186547) {
      const n = ((((((3.52624965998911e-02 * z + 0.700383064443688) * z + 6.37396220353165) * z + 33.912866078383) * z + 112.079291497871) * z + 221.213596169931) * z + 220.206867912376);
      const d = (((((((8.83883476483184e-02 * z + 1.75566716318264) * z + 16.064177579207) * z + 86.7807322029461) * z + 296.564248779674) * z + 637.333633378831) * z + 793.826512519948) * z + 440.413735824752);
      c = e * n / d;
    } else c = e / (z + 1 / (z + 2 / (z + 3 / (z + 4 / (z + 0.65))))) / 2.506628274631;
  }
  return x > 0 ? 1 - c : c;
}
export function PhiInv(p) {
  if (p <= 0) return -Infinity; if (p >= 1) return Infinity;
  const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239],
    b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572],
    c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783],
    d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416];
  let x; const t = 0.02425;
  const tail = q => (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
  if (p < t) x = tail(Math.sqrt(-2 * Math.log(p)));
  else if (p > 1 - t) x = -tail(Math.sqrt(-2 * Math.log(1 - p)));
  else { const q = p - 0.5, r = q * q; x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1); }
  const u = (Phi(x) - p) / phi(x);           // one Halley step
  return x - u / (1 + x * u / 2);
}

/* ---- random numbers: seeded sfc32, polar normals, so every experiment can be repeated */
export function rng(seed = 1) {
  let a = 0x9E3779B9 ^ seed, b = 0x243F6A88, c = 0xB7E15162, d = seed | 1, spare = null;
  const u = () => { a |= 0; b |= 0; c |= 0; d |= 0; const t = (a + b | 0) + d | 0; d = d + 1 | 0; a = b ^ b >>> 9; b = c + (c << 3) | 0; c = c << 21 | c >>> 11; c = c + t | 0; return (t >>> 0) / 4294967296; };
  for (let i = 0; i < 20; i++) u();
  const n = () => { if (spare !== null) { const s = spare; spare = null; return s; } let x, y, s; do { x = 2 * u() - 1; y = 2 * u() - 1; s = x * x + y * y; } while (s >= 1 || s === 0); const f = Math.sqrt(-2 * Math.log(s) / s); spare = y * f; return x * f; };
  return { u, n };
}

/* ---- Black-Scholes-Merton */
export function bs(S, K, T, r, v, kind = 'call', q = 0) {
  const w = kind === 'call' ? 1 : -1, F = S * Math.exp(-q * T), D = K * Math.exp(-r * T), sv = v * Math.sqrt(T);
  if (!(sv > 0)) { const itm = w * (F - D) > 0; return { price: Math.max(w * (F - D), 0), delta: itm ? w * Math.exp(-q * T) : 0, gamma: 0, vega: 0, theta: 0, rho: itm ? w * T * D : 0, d1: NaN, d2: NaN }; }
  const d1 = (Math.log(S / K) + (r - q + v * v / 2) * T) / sv, d2 = d1 - sv, N1 = Phi(w * d1), N2 = Phi(w * d2), f = phi(d1);
  return { price: w * (F * N1 - D * N2), delta: w * Math.exp(-q * T) * N1, gamma: Math.exp(-q * T) * f / (S * sv), vega: F * f * Math.sqrt(T),
    theta: -F * f * v / (2 * Math.sqrt(T)) - w * r * D * N2 + w * q * F * N1, rho: w * T * D * N2, d1, d2 };
}
export function impliedVol(p, S, K, T, r, kind = 'call', q = 0) {
  let a = 1e-6, b = 5; const f = v => bs(S, K, T, r, v, kind, q).price - p;
  if (!isFinite(p) || f(a) > 0 || f(b) < 0) return NaN;
  for (let i = 0; i < 100 && b - a > 1e-12; i++) { const m = (a + b) / 2; f(m) > 0 ? b = m : a = m; }
  return (a + b) / 2;
}

/* ---- paths and Monte Carlo */
export function paths({ model = 'gbm', S0 = 100, mu = 0, sigma = 0.2, T = 1, n = 252, m = 50, seed = 1 }) {
  const g = rng(seed), dt = T / n, sd = Math.sqrt(dt), out = [];
  for (let j = 0; j < m; j++) {
    const x = new Float64Array(n + 1); let w = 0; x[0] = model === 'gbm' ? S0 : 0;
    for (let i = 1; i <= n; i++) {
      w += model === 'walk' ? (g.u() < 0.5 ? -sd : sd) : sd * g.n();
      x[i] = model === 'gbm' ? S0 * Math.exp((mu - sigma * sigma / 2) * i * dt + sigma * w) : mu * i * dt + sigma * w;
    }
    out.push(x);
  }
  return { t: range(0, T, n + 1), paths: out };
}
/* running estimate with its standard error at log-spaced checkpoints; steps>1 uses an Euler scheme so its bias is visible */
export function mcOption({ S = 100, K = 100, T = 1, r = 0.05, v = 0.2, q = 0, kind = 'call', n = 20000, method = 'plain', seed = 1, steps = 0, payoff = 'european', B = 0 }) {
  const g = rng(seed), w = kind === 'call' ? 1 : -1, D = Math.exp(-r * T), M = Math.max(steps, 1), dt = T / M, dr = (r - q - v * v / 2) * dt, sv = v * Math.sqrt(dt), fwd = S * Math.exp(-q * T);
  const euler = method === 'euler';
  const one = s => { // returns [discounted payoff, discounted terminal price] for sign s of a stored draw set
    let x = S, avg = 0, alive = true;
    for (let i = 0; i < M; i++) { const z = s * draws[i]; x = euler ? x * (1 + (r - q) * dt + sv * z) : x * Math.exp(dr + sv * z); avg += x; if (payoff === 'barrier' && x >= B) alive = false; }
    const e = payoff === 'asian' ? avg / M : x;
    return [alive ? D * Math.max(w * (e - K), 0) : 0, D * x];
  };
  const draws = new Float64Array(M), anti = method === 'antithetic', N = anti ? Math.floor(n / 2) : n;
  let k = 0, my = 0, mc = 0, syy = 0, scc = 0, syc = 0, next = 16; const track = [];
  for (let i = 0; i < N; i++) {
    for (let j = 0; j < M; j++) draws[j] = g.n();
    let [y, c] = one(1); if (anti) { const [y2, c2] = one(-1); y = (y + y2) / 2; c = (c + c2) / 2; }
    k++; const dy = y - my, dc = c - mc; my += dy / k; mc += dc / k; syy += dy * (y - my); scc += dc * (c - mc); syc += dy * (c - mc);
    if (k >= next || i === N - 1) {
      let est = my, s2 = syy / (k - 1); if (method === 'control') { const b = syc / scc; est = my - b * (mc - fwd); s2 = Math.max(syy - b * syc, 0) / (k - 1); }
      track.push({ n: anti ? 2 * k : k, est, se: Math.sqrt(s2 / k) }); next = Math.max(k + 1, Math.ceil(k * 1.09));
    }
  }
  return { ...track.at(-1), track };
}

/* ---- binomial tree. full=true returns the lattice for drawing */
export function crr({ S = 100, K = 100, T = 1, r = 0.05, v = 0.2, q = 0, n = 100, kind = 'call', american = false, full = false }) {
  const w = kind === 'call' ? 1 : -1, dt = T / n, u = Math.exp(v * Math.sqrt(dt)), p = (Math.exp((r - q) * dt) - 1 / u) / (u - 1 / u), D = Math.exp(-r * dt);
  if (!(p > 0 && p < 1)) return { price: NaN, p, u };
  let V = Array.from({ length: n + 1 }, (_, i) => Math.max(w * (S * u ** (n - 2 * i) - K), 0)); const nodes = full ? [V.map((x, i) => ({ s: S * u ** (n - 2 * i), v: x, ex: x > 0 }))] : null; let lvl1;
  for (let j = n - 1; j >= 0; j--) {
    const N = new Array(j + 1);
    for (let i = 0; i <= j; i++) { const c = D * (p * V[i] + (1 - p) * V[i + 1]), s = S * u ** (j - 2 * i), x = w * (s - K); N[i] = american && x > c ? x : c; if (full) (nodes[n - j] ||= [])[i] = { s, v: N[i], ex: american && x > c }; }
    if (j === 1) lvl1 = N; if (j === 0) { return { price: N[0], p, u, d: 1 / u, delta: ((lvl1 || V)[0] - (lvl1 || V)[1]) / (S * (u - 1 / u)), nodes: full ? nodes.reverse() : null }; }
    V = N;
  }
}

/* ---- Heston by the Lewis integral, little-trap characteristic function */
const C = { mul: (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]], div: (a, b) => { const d = b[0] * b[0] + b[1] * b[1]; return [(a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d]; }, add: (a, b) => [a[0] + b[0], a[1] + b[1]], sub: (a, b) => [a[0] - b[0], a[1] - b[1]], sc: (a, k) => [a[0] * k, a[1] * k], exp: a => { const e = Math.exp(a[0]); return [e * Math.cos(a[1]), e * Math.sin(a[1])]; }, log: a => [Math.log(Math.hypot(a[0], a[1])), Math.atan2(a[1], a[0])], sqrt: a => { const r = Math.hypot(a[0], a[1]), s = Math.sqrt((r + Math.abs(a[0])) / 2); if (s === 0) return [0, 0]; return a[0] >= 0 ? [s, a[1] / (2 * s)] : [Math.abs(a[1]) / (2 * s), a[1] < 0 ? -s : s]; } };
function hestonCF(u, T, { kappa, theta, xi, rho, v0 }) { // u complex
  const iu = [-u[1], u[0]], b = [kappa - rho * xi * iu[0], -rho * xi * iu[1]];
  const d = C.sqrt(C.add(C.mul(b, b), C.sc(C.add(iu, C.mul(u, u)), xi * xi))), bm = C.sub(b, d), g = C.div(bm, C.add(b, d)), e = C.exp(C.sc(d, -T));
  const one = [1, 0], ge = C.sub(one, C.mul(g, e)), A = C.sc(C.sub(C.sc(bm, T), C.sc(C.log(C.div(ge, C.sub(one, g))), 2)), kappa * theta / (xi * xi));
  const D = C.div(C.mul(C.sc(bm, 1 / (xi * xi)), C.sub(one, e)), ge);
  return C.exp(C.add(A, C.sc(D, v0)));
}
export function hestonCalls(S, Ks, T, r, p, q = 0, umax = 120, n = 2400) {
  const F = S * Math.exp((r - q) * T), h = umax / n, cf = [];
  for (let i = 0; i <= n; i++) { const u = i * h, z = hestonCF([u, -0.5], T, p), w = (i === 0 || i === n ? 1 : i % 2 ? 4 : 2) / (u * u + 0.25); cf.push([z[0] * w, z[1] * w, u]); }
  return Ks.map(K => { const k = Math.log(F / K); let s = 0; for (const [a, b, u] of cf) s += Math.cos(k * u) * a - Math.sin(k * u) * b; return Math.exp(-r * T) * (F - Math.sqrt(F * K) / Math.PI * s * h / 3); });
}

/* ---- volatility models */
export const ewma = (r, lam = 0.94) => { const h = new Array(r.length); h[0] = variance(r, 0); for (let t = 1; t < r.length; t++) h[t] = lam * h[t - 1] + (1 - lam) * r[t - 1] ** 2; return h; };
export const garchFilter = ([w, a, b], r) => { const h = new Array(r.length); h[0] = variance(r, 0); for (let t = 1; t < r.length; t++) h[t] = w + a * r[t - 1] ** 2 + b * h[t - 1]; return h; };
export function nelderMead(f, x0, { step = 0.1, tol = 1e-9, max = 1500 } = {}) {
  const n = x0.length; let s = [x0, ...x0.map((_, i) => x0.map((x, j) => j === i ? x * (1 + step) + 1e-4 : x))].map(x => ({ x, f: f(x) }));
  for (let it = 0; it < max; it++) {
    s.sort((a, b) => a.f - b.f); if (Math.abs(s[n].f - s[0].f) < tol * (1 + Math.abs(s[0].f)) && Math.max(...s[n].x.map((x, j) => Math.abs(x - s[0].x[j]))) < 1e-6) break;
    const c = x0.map((_, j) => sum(s.slice(0, n).map(p => p.x[j])) / n), at = k => { const x = c.map((v, j) => v + k * (s[n].x[j] - v)); return { x, f: f(x) }; };
    const R = at(-1); if (R.f < s[0].f) { const E = at(-2); s[n] = E.f < R.f ? E : R; } else if (R.f < s[n - 1].f) s[n] = R;
    else { const K = R.f < s[n].f ? at(-0.5) : at(0.5); if (K.f < Math.min(R.f, s[n].f)) s[n] = K; else s = s.map((p, i) => i ? (x => ({ x, f: f(x) }))(p.x.map((v, j) => s[0].x[j] + 0.5 * (v - s[0].x[j]))) : p); }
  }
  return s.sort((a, b) => a.f - b.f)[0];
}
export function garchFit(ret) {
  const m = mean(ret), x = ret.map(r => r - m), s = std(x, 0), y = x.map(v => v / s);
  const nll = ([w, a, b]) => { if (w <= 0 || a < 0 || b < 0 || a + b >= 0.9999) return 1e10; let h = 1, L = 0; for (let t = 0; t < y.length; t++) { if (t) h = w + a * y[t - 1] ** 2 + b * h; L += Math.log(2 * Math.PI * h) + y[t] ** 2 / h; } return L / 2; };
  const best = [[0.05, 0.08, 0.87], [0.02, 0.12, 0.85]].map(z => nelderMead(nll, z)).sort((a, b) => a.f - b.f)[0], [w, a, b] = best.x;
  return { omega: w * s * s, alpha: a, beta: b, persistence: a + b, longRunVol: Math.sqrt(w * s * s / (1 - a - b) * 252), mean: m, h: garchFilter([w * s * s, a, b], x) };
}

/* ---- linear algebra and portfolios */
export const dot = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; };
export const matvec = (A, x) => A.map(r => dot(r, x));
export function solve(A, b) {
  const n = b.length, M = A.map((r, i) => [...r, b[i]]);
  for (let i = 0; i < n; i++) { let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(M[k][i]) > Math.abs(M[p][i])) p = k; [M[i], M[p]] = [M[p], M[i]]; for (let k = i + 1; k < n; k++) { const f = M[k][i] / M[i][i]; if (f) for (let j = i; j <= n; j++) M[k][j] -= f * M[i][j]; } }
  const x = new Array(n); for (let i = n - 1; i >= 0; i--) { let s = M[i][n]; for (let j = i + 1; j < n; j++) s -= M[i][j] * x[j]; x[i] = s / M[i][i]; } return x;
}
export const cholesky = A => { const n = A.length, L = A.map(() => new Array(n).fill(0)); for (let i = 0; i < n; i++) for (let j = 0; j <= i; j++) { let s = A[i][j]; for (let k = 0; k < j; k++) s -= L[i][k] * L[j][k]; if (i === j) { if (s <= 0) return null; L[i][i] = Math.sqrt(s); } else L[i][j] = s / L[j][j]; } return L; };
/* min x'Px/2 + c'x subject to sum(x)=1, optional mu'x=target, lo<=x<=hi. ADMM in the OSQP splitting, then an active-set polish. */
export function qp(P, c, { mu = null, target = 0, lo = -1e6, hi = 1e6 } = {}) {
  const n = P.length, k = 1 / Math.max(...P.map((r, i) => r[i])), A = [new Array(n).fill(1)], l = [1], u = [1], rho = [1e3];
  if (mu) { const s = 1 / Math.max(...mu.map(Math.abs)); A.push(mu.map(m => m * s)); l.push(target * s); u.push(target * s); rho.push(1e3); }
  for (let i = 0; i < n; i++) { A.push(range(0, n - 1, n).map(j => +(j === i))); l.push(lo); u.push(hi); rho.push(1); }
  const H = P.map((r, i) => r.map((v, j) => k * v + (i === j ? 1e-6 : 0) + sum(A.map((a, m) => rho[m] * a[i] * a[j])))), m = A.length;
  const Hi = range(0, n - 1, n).map(j => solve(H, range(0, n - 1, n).map(i => +(i === j)))); // columns of the inverse
  let x = new Array(n).fill(1 / n), z = matvec(A, x), y = new Array(m).fill(0), res = 1;
  for (let it = 0; it < 6000 && res > 1e-9; it++) {
    const t = z.map((v, i) => rho[i] * v - y[i]), rhs = x.map((v, j) => 1e-6 * v - k * c[j] + sum(A.map((a, i) => a[j] * t[i])));
    x = matvec(Hi, rhs); const Ax = matvec(A, x), z0 = z; z = Ax.map((v, i) => Math.min(u[i], Math.max(l[i], v + y[i] / rho[i])));
    y = y.map((v, i) => v + rho[i] * (Ax[i] - z[i])); res = Math.max(...Ax.map((v, i) => Math.abs(v - z[i])), ...z.map((v, i) => Math.abs(v - z0[i])));
  }
  if (Math.abs(sum(x) - 1) > 1e-4 || (mu && Math.abs(dot(mu, x) - target) > 1e-4 * Math.max(...mu.map(Math.abs)))) return null; // infeasible
  const at = x.map(v => v < lo + 1e-5 ? lo : v > hi - 1e-5 ? hi : null), F = at.map((v, i) => v === null ? i : -1).filter(i => i >= 0), E = [new Array(n).fill(1)].concat(mu ? [mu] : []), e = [1].concat(mu ? [target] : []);
  if (F.length > E.length) { const N = F.length + E.length, K = Array.from({ length: N }, () => new Array(N).fill(0)), b = new Array(N).fill(0);
    F.forEach((i, a) => { F.forEach((j, d) => K[a][d] = k * P[i][j]); E.forEach((r, d) => K[a][F.length + d] = K[F.length + d][a] = r[i]); b[a] = -k * c[i] - k * sum(at.map((v, j) => v === null ? 0 : P[i][j] * v)); });
    E.forEach((r, d) => b[F.length + d] = e[d] - sum(at.map((v, j) => v === null ? 0 : r[j] * v)));
    const s = solve(K, b), w = at.slice(); F.forEach((i, a) => w[i] = s[a]); if (w.every(v => isFinite(v) && v > lo - 1e-9 && v < hi + 1e-9)) return w; }
  return x;
}
export const minVar = (cov, o = {}) => qp(cov, cov.map(() => 0), o);
export function maxSharpe(mu, cov, rf, box) { // golden search over the frontier: Sharpe is quasi-concave along it
  const sr = w => w ? (dot(mu, w) - rf) / Math.sqrt(dot(w, matvec(cov, w))) : -1e9, g = minVar(cov, box); if (!g) return null; let a = dot(mu, g), b = Math.max(...mu) * (box.hi > 1 ? 4 : 1); const f = m => minVar(cov, { ...box, mu, target: m });
  while (b - a > 1e-6) { const c = a + 0.382 * (b - a), d = a + 0.618 * (b - a); sr(f(c)) > sr(f(d)) ? b = d : a = c; } return f((a + b) / 2) || g;
}

/* ---- risk */
export function varES(x, alpha = 0.99, method = 'historical', { df = 5, n = 50000, seed = 1 } = {}) {
  const m = mean(x), s = std(x);
  if (method === 'normal') { const z = PhiInv(alpha); return { VaR: s * z - m, ES: s * phi(z) / (1 - alpha) - m }; }
  let L = x.map(r => -r);
  if (method === 'student') { const g = rng(seed), k = s * Math.sqrt((df - 2) / df); L = Array.from({ length: n }, () => { let c = 0; for (let i = 0; i < df; i++) c += g.n() ** 2; return -(m + k * g.n() / Math.sqrt(c / df)); }); }
  const v = quantile(L, alpha), t = L.filter(l => l >= v); return { VaR: v, ES: mean(t) };
}

/* ---- rates */
export function bond({ face = 100, c = 0.05, y = 0.05, T = 10, f = 2 }) { const n = Math.round(T * f); let P = 0, D = 0, X = 0; const cf = []; for (let k = 1; k <= n; k++) { const a = face * c / f + (k === n ? face : 0), pv = a * (1 + y / f) ** -k; P += pv; D += k / f * pv; X += pv * k * (k + 1); cf.push({ t: k / f, pv, a }); } return { price: P, macaulay: D / P, modified: D / P / (1 + y / f), convexity: X / (P * f * f * (1 + y / f) ** 2), cf }; }
export const interp = (x, X, Y) => { if (x <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (x <= X[i]) return Y[i - 1] + (Y[i] - Y[i - 1]) * (x - X[i - 1]) / (X[i] - X[i - 1]); return Y.at(-1); };
export function bootstrapPar(ten, par, f = 2) { const n = Math.round(ten.at(-1) * f), t = [], df = []; let S = 0; for (let i = 1; i <= n; i++) { const c = interp(i / f, ten, par), d = (1 - c / f * S) / (1 + c / f); S += d; t.push(i / f); df.push(d); } return { t, df, zero: df.map((d, i) => -Math.log(d) / t[i]), fwd: df.map((d, i) => -Math.log(d / (i ? df[i - 1] : 1)) * f), par: t.map(x => interp(x, ten, par)) }; }
export const nelsonSiegel = (t, b0, b1, b2, tau) => { const x = t / tau, g = (1 - Math.exp(-x)) / x; return b0 + b1 * g + b2 * (g - Math.exp(-x)); };
export const vasicekZCB = (r0, a, b, s, T) => { const B = (1 - Math.exp(-a * T)) / a; return Math.exp((B - T) * (b - s * s / (2 * a * a)) - s * s * B * B / (4 * a) - B * r0); };

/* trinomial tree (Boyle): u = exp(σ√(2Δt)), probabilities matched to the lognormal step */
export function trinomial({ S = 100, K = 100, T = 1, r = 0.05, v = 0.2, q = 0, n = 100, kind = 'call', american = false }) {
  const dt = T / n, u = Math.exp(v * Math.sqrt(2 * dt)), D = Math.exp(-r * dt), a = Math.exp((r - q) * dt / 2), b = Math.exp(-v * Math.sqrt(dt / 2)), c = 1 / b, pu = ((a - b) / (c - b)) ** 2, pd = ((c - a) / (c - b)) ** 2, pm = 1 - pu - pd, w = kind === 'call' ? 1 : -1;
  if (!(pu > 0 && pd > 0 && pm > 0)) return { price: NaN, pu, pd, pm, u }; let V = new Float64Array(2 * n + 1); for (let j = -n; j <= n; j++) V[j + n] = Math.max(w * (S * u ** j - K), 0);
  for (let i = n - 1; i >= 0; i--) { const W = new Float64Array(2 * i + 1); for (let j = 0; j < 2 * i + 1; j++) { W[j] = D * (pu * V[j + 2] + pm * V[j + 1] + pd * V[j]); if (american) W[j] = Math.max(W[j], w * (S * u ** (j - i) - K)); } V = W; }
  return { price: V[0], pu, pd, pm, u };
}
/* discretisation error of dS = rS dt + vS dW for a call: the same Brownian path drives the scheme and the exact solution */
export function schemeErrors({ S = 100, K = 100, T = 1, r = 0.05, v = 0.4, steps = [1, 2, 4, 8, 16, 32], n = 4000, seed = 1 }) {
  return steps.map(m => { const g = rng(seed * 101 + m), dt = T / m, q = Math.sqrt(dt), D = Math.exp(-r * T); let se = 0, sm = 0; const we = [], wm = []; for (let i = 0; i < n; i++) { let W = 0, a = S, b = S; for (let k = 0; k < m; k++) { const d = q * g.n(); W += d; a *= 1 + r * dt + v * d; b *= 1 + r * dt + v * d + .5 * v * v * (d * d - dt); } const x = S * Math.exp((r - v * v / 2) * T + v * W), y = Math.max(x - K, 0); se += Math.abs(a - x); sm += Math.abs(b - x); we.push(D * (Math.max(a - K, 0) - y)); wm.push(D * (Math.max(b - K, 0) - y)); } return { m, strongE: se / n, strongM: sm / n, weakE: mean(we), weakM: mean(wm), seE: std(we) / Math.sqrt(n), seM: std(wm) / Math.sqrt(n) }; });
}
