/* A small Markdown dialect for lessons: headings, lists, tables, $maths$, fenced code, and ::: blocks.
   Blocks: def, thm, warn, ex, side, derive (steps start with "-- title"), and placeholders fig, quiz, code, table that views hydrate. */
import { esc } from './ui.js';
export const tex = (s, d = false) => { try { return katex.renderToString(s, { displayMode: d, throwOnError: false, strict: 'ignore', macros: { '\\E': '\\mathbb{E}', '\\P': '\\mathbb{P}', '\\Q': '\\mathbb{Q}', '\\F': '\\mathcal{F}', '\\N': '\\mathcal{N}', '\\Var': '\\operatorname{Var}', '\\Cov': '\\operatorname{Cov}', '\\dd': '\\mathrm{d}', '\\R': '\\mathbb{R}' } }); } catch { return esc(s); } };
export function inline(s) {
  const keep = [], k = x => '\u0001' + (keep.push(x) - 1) + '\u0002';
  s = String(s).replace(/`([^`]+)`/g, (_, c) => k('<code>' + esc(c) + '</code>')).replace(/\\\$/g, () => k('$')).replace(/\$([^$]+)\$/g, (_, c) => k(tex(c)));
  s = s.replace(/(\w)'(\w)/g, '$1’$2').replace(/(\w)'/g, '$1’').replace(/"([^"\n]+)"/g, '“$1”');
  s = esc(s).replace(/\[\[([^\]|]+)\|([^\]]+)\]\]/g, (_, r, t) => `<a href="#${r}">${t}</a>`)
    .replace(/\[([^\]]+)\]\((https?:[^)\s]+|#[\w-]+)\)/g, (_, t, u) => `<a href="${u}"${u[0] === '#' ? '' : ' target="_blank" rel="noopener"'}>${t}</a>`)
    .replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/(^|[^*])\*([^*\s][^*]*)\*/g, '$1<i>$2</i>');
  return s.replace(/\u0001(\d+)\u0002/g, (_, i) => keep[i]);
}
/* for notes, notebooks and tutor replies: Python blocks are shown, not made runnable */
export const mdPlain = s => md(s).replace(/<div class="cell" data-py data-title="[^"]*"><textarea hidden>([\s\S]*?)<\/textarea><\/div>/g, '<pre class="scroll"><code>$1</code></pre>');
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export function md(src) {
  const L = src.replace(/\r/g, '').split('\n'); let i = 0, out = '';
  const para = []; const flush = () => { if (para.length) { out += '<p>' + inline(para.join(' ')) + '</p>'; para.length = 0; } };
  while (i < L.length) {
    const l = L[i]; let m;
    if (!l.trim()) { flush(); i++; continue; }
    if ((m = l.match(/^(:{3,})(\w+)\s*(.*)$/))) {
      flush(); if (['fig', 'quiz', 'code', 'lab', 'table'].includes(m[2])) { out += block(m[2], m[3], ''); i++; continue; }
      const body = []; i++; let depth = 1;
      while (i < L.length) { if (/^:::(?!fig|quiz|code|lab|table)\w/.test(L[i])) depth++; else if (/^:::\s*$/.test(L[i]) && --depth === 0) break; body.push(L[i++]); } i++;
      out += block(m[2], m[3], body.join('\n')); continue;
    }
    if ((m = l.match(/^```(\w*)\s*(.*)$/))) { flush(); const b = []; i++; while (i < L.length && !/^```/.test(L[i])) b.push(L[i++]); i++; out += m[1] === 'python' ? `<div class="cell" data-py data-title="${esc(m[2])}"><textarea hidden>${esc(b.join('\n'))}</textarea></div>` : `<pre class="scroll"><code>${esc(b.join('\n'))}</code></pre>`; continue; }
    if (l.trim().startsWith('$$')) { flush(); let b = l.trim().slice(2); if (b.endsWith('$$') && b.length) { b = b.slice(0, -2); i++; } else { i++; while (i < L.length && !L[i].includes('$$')) b += '\n' + L[i++]; b += '\n' + (L[i] || '').replace('$$', ''); i++; } out += '<div class="eq">' + tex(b, true) + '</div>'; continue; }
    if ((m = l.match(/^(#{2,4})\s+(.*)$/))) { flush(); const n = m[1].length, [a, b] = m[2].split(' | '); out += `<h${n} id="s-${slug(a)}" data-short="${esc(a)}"><span>${inline(b || a)}</span></h${n}>`; i++; continue; }
    if (/^\|/.test(l)) { flush(); const rows = []; while (i < L.length && /^\|/.test(L[i])) rows.push(L[i++].replace(/\\\|/g, '\u0003').replace(/\[\[([^\]|]+)\|/g, '[[$1\u0003').replace(/^\||\|\s*$/g, '').split('|').map(c => c.trim().replace(/\u0003/g, '|'))); const [hd, , ...bd] = rows; out += '<div class="scroll"><table><thead><tr>' + hd.map(c => `<th>${inline(c)}</th>`).join('') + '</tr></thead><tbody>' + bd.map(r => '<tr>' + r.map(c => `<td>${inline(c)}</td>`).join('') + '</tr>').join('') + '</tbody></table></div>'; continue; }
    if ((m = l.match(/^(\d+\.|-)\s+/))) { flush(); const ol = m[1] !== '-', items = []; while (i < L.length && (/^(\d+\.|-)\s+/.test(L[i]) || /^\s{2,}\S/.test(L[i]))) { if (/^\s/.test(L[i])) items[items.length - 1] += ' ' + L[i].trim(); else items.push(L[i].replace(/^(\d+\.|-)\s+/, '')); i++; } out += (ol ? '<ol>' : '<ul>') + items.map(x => `<li>${inline(x)}</li>`).join('') + (ol ? '</ol>' : '</ul>'); continue; }
    para.push(l.trim()); i++;
  }
  flush(); return out;
}
function block(t, arg, body) {
  if (t === 'derive') { const st = body.split(/^-- /m).slice(1).map(s => { const k = s.indexOf('\n'); return [s.slice(0, k), s.slice(k + 1)]; }); return `<section class="derive"><header><b>${inline(arg)}</b><span class="seg"><button type="button" data-m="read" aria-pressed="true">Read it</button><button type="button" data-m="try" aria-pressed="false">Work it yourself</button></span></header><ol>${st.map(([h, b]) => `<li><b>${inline(h)}</b>${md(b)}</li>`).join('')}</ol><div class="next" hidden></div></section>`; }
  if (t === 'side') return `<aside class="side">${arg ? `<h4>${inline(arg)}</h4>` : ''}${md(body)}</aside>`;
  if (['fig', 'quiz', 'code', 'lab', 'table'].includes(t)) return `<div data-${t}="${esc(arg)}"></div>`;
  return `<div class="box ${t}">${arg ? `<h4>${inline(arg)}</h4>` : ''}${md(body)}</div>`;
}
/* derivation controls: "work it yourself" hides everything after the first step and reveals on request */
export function hydrateDerivations(root) {
  for (const d of root.querySelectorAll('.derive')) {
    const li = [...d.querySelectorAll('ol>li')], nx = d.querySelector('.next'); let shown = li.length;
    const paint = tryit => { li.forEach((x, i) => x.hidden = i >= shown); nx.hidden = !tryit; if (tryit) { nx.innerHTML = ''; if (shown < li.length) { const b = document.createElement('button'); b.type = 'button'; b.className = 'btn sm'; b.textContent = 'Check: show step ' + (shown + 1); b.onclick = () => { shown++; paint(true); }; nx.append(b, 'Next: ' + li[shown].querySelector('b').textContent + '. Write it on paper before you look.'); } else nx.append('That is the whole derivation. If any step surprised you, hide it and start again.'); } };
    d.querySelectorAll('.seg button').forEach(b => b.onclick = () => { d.querySelectorAll('.seg button').forEach(x => x.setAttribute('aria-pressed', x === b)); const t = b.dataset.m === 'try'; shown = t ? 1 : li.length; paint(t); });
  }
}
