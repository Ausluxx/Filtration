/* Python kernel. Runs Pyodide (CPython compiled to WebAssembly) off the main thread, so a slow cell can always be stopped. */
let py, queue = Promise.resolve();
const say = (id, type, data) => postMessage({ id, type, data });
const RUNNER = String.raw`
import ast, sys, io, json, base64, traceback, builtins, os, warnings
os.environ["FILTRATION_DATA"] = "/data"; sys.path.insert(0, "/lib/filt")
_spaces = {}
def _tidy(e):
    if isinstance(e, SyntaxError) and e.filename == "cell": return "".join(traceback.format_exception_only(type(e), e))
    tb = e.__traceback__
    while tb and tb.tb_frame.f_code.co_filename not in ("cell", "tests"): tb = tb.tb_next
    return "".join(traceback.format_exception(type(e), e, tb or e.__traceback__))
def _figs():
    if "matplotlib.pyplot" not in sys.modules: return []
    import matplotlib.pyplot as plt; out = []
    for n in plt.get_fignums():
        b = io.BytesIO(); plt.figure(n).savefig(b, format="png", dpi=130, bbox_inches="tight"); out.append(base64.b64encode(b.getvalue()).decode())
    plt.close("all"); return out
def _style():
    import matplotlib; matplotlib.use("Agg"); matplotlib.rcParams.update({"figure.figsize": (7.2, 3.6), "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e3e4e6", "grid.linewidth": .7, "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False,
        "axes.prop_cycle": matplotlib.cycler(color=["#2340D0", "#C8371E", "#008573", "#B07A00", "#8A3FA8"])})
def _run(code, space):
    ns = _spaces.setdefault(space, {"__name__": "__main__"}); r = {}
    try:
        t = ast.parse(code, "cell"); last = t.body.pop() if t.body and isinstance(t.body[-1], ast.Expr) else None
        exec(compile(t, "cell", "exec"), ns)
        if last is not None:
            v = eval(compile(ast.Expression(last.value), "cell", "eval"), ns)
            if v is not None and type(v).__module__.split(".")[0] != "matplotlib" and not (isinstance(v, list) and v and type(v[0]).__module__.split(".")[0] == "matplotlib"):
                if hasattr(v, "to_frame") and hasattr(v, "index") and not hasattr(v, "columns") and v.__class__.__name__ == "Series": v = v.to_frame()
                h = getattr(v, "_repr_html_", None); r["html" if h else "text"] = v.to_html(max_rows=24, max_cols=14, border=0) if h and hasattr(v, "to_html") else (h() if h else repr(v))
    except BaseException as e: r["error"] = _tidy(e)
    try: r["figs"] = _figs()
    except Exception as e: r["error"] = r.get("error") or _tidy(e)
    return json.dumps(r)
def _grade(code, tests):
    ns = {"__name__": "__main__", "SOURCE": code}; res = []
    try: exec(compile(code, "cell", "exec"), ns)
    except BaseException as e: return json.dumps({"error": _tidy(e), "tests": []})
    T = dict(ns)
    try: exec(compile(tests, "tests", "exec"), T)
    except BaseException as e: return json.dumps({"error": "The tests could not call your code.\n" + _tidy(e), "tests": []})
    for k, fn in list(T.items()):
        if k.startswith("test_") and k not in ns:
            d = (fn.__doc__ or k).strip()
            try: fn(); res.append([d, True, ""])
            except AssertionError as e: res.append([d, False, str(e) or "The check did not hold."])
            except BaseException as e: res.append([d, False, "".join(traceback.format_exception_only(type(e), e)).strip()])
    figs = _figs(); return json.dumps({"tests": res, "figs": figs})
`;
/* Packages are loaded only when a cell imports them, so a first cell that uses plain Python needs about 6 MB and not 40. */
const PK = { numpy: 'numpy', scipy: 'scipy', pandas: 'pandas', matplotlib: 'matplotlib', statsmodels: 'statsmodels', sklearn: 'scikit-learn', sympy: 'sympy', cvxpy: 'cvxpy-base', filtration: ['numpy', 'scipy', 'pandas'] }, loaded = new Set();
async function boot(id, { base, files }) {
  say(id, 'progress', 'Loading Python'); importScripts(base + 'pyodide.js'); py = await loadPyodide({ indexURL: base }); py.FS.mkdirTree('/data'); py.FS.mkdirTree('/lib/filt');
  for (const [p, t] of Object.entries(files)) py.FS.writeFile(p, t); py.runPython(RUNNER); return { python: py.runPython('import sys; sys.version.split()[0]') };
}
async function need(id, code) {
  const c = py.pyimport('pyodide.code'); let found; try { found = c.find_imports(code); } catch { return; } finally { c.destroy(); } const names = found.toJs(); found.destroy();
  const want = [...new Set(names.flatMap(n => PK[n] || []))].filter(n => !loaded.has(n)); if (!want.length) return; say(id, 'progress', 'Loading ' + want.join(', ')); let err = ''; await py.loadPackage(want, { messageCallback() { }, errorCallback(m) { err = m; } }); if (err && /fail|not found|error/i.test(err)) throw new Error('Could not load ' + want.join(', ') + '. Check your internet connection, or use the desktop package, which includes them. (' + err.slice(0, 160) + ')'); want.forEach(n => loaded.add(n));
}
async function handle({ id, cmd, ...a }) {
  try {
    if (cmd === 'boot') return say(id, 'done', await boot(id, a));
    if (cmd === 'files') { for (const [p, t] of Object.entries(a.files)) py.FS.writeFile(p, t); return say(id, 'done', 1); }
    py.setStdout({ batched: s => say(id, 'out', s + '\n') }); py.setStderr({ batched: s => say(id, 'out', s + '\n') });
    const plots = /\.plot\b|\.hist\(/.test(a.code) ? '\nimport matplotlib' : ''; await need(id, a.code + plots); if (a.tests) await need(id, a.tests); if (loaded.has('matplotlib') && !loaded.has('style')) { py.runPython('_style()'); loaded.add('style'); }
    say(id, 'start'); const fn = py.globals.get(cmd === 'run' ? '_run' : '_grade'), r = cmd === 'run' ? fn(a.code, a.space) : fn(a.code, a.tests); fn.destroy(); say(id, 'done', JSON.parse(r));
  } catch (e) { say(id, 'fail', String(e?.message || e)); }
}
onmessage = e => { queue = queue.then(() => handle(e.data)); };
