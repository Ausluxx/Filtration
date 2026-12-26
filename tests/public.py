"""The published version, served like a static host with the headers of dist/public/_headers.
  python tools/build_public.py && python tests/public.py [--pyodide DIR]      DIR stands in for the jsDelivr CDN.
  python tests/public.py --url https://name.github.io/filtration/     checks the site that is really online."""
import functools, http.server, json, os, re, sys, threading
os.environ["PW_EXPERIMENTAL_SERVICE_WORKER_NETWORK_EVENTS"] = "1"
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); site = os.path.abspath(os.path.join(here, "..", "dist", "public")); PY = sys.argv[sys.argv.index("--pyodide") + 1] if "--pyodide" in sys.argv else None; ok, bad, errors = 0, [], []
rules = [l.strip().split(": ", 1) for l in open(os.path.join(site, "_headers")).read().split("/vendor/*")[0].split("\n")[1:] if ": " in l]
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): [self.send_header(k, v) for k, v in rules]; super().end_headers()
    def log_message(self, *a): pass
    def translate_path(self, p): return super().translate_path(p[11:] if p.startswith('/filtration/') else '/missing')      # GitHub Pages serves a project in a subfolder
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8793), functools.partial(H, directory=site)); threading.Thread(target=srv.serve_forever, daemon=True).start(); base = sys.argv[sys.argv.index("--url") + 1].rstrip("/") + "/" if "--url" in sys.argv else "http://localhost:8793/filtration/"
def check(name, c, info=""):
    global ok
    if c: ok += 1
    else: bad.append(name); print("FAIL", name, str(info)[-400:], flush=True)
present = lambda f: os.path.exists(os.path.join(site, f)); check("restricted data are absent", not any(present(f"data/{n}.csv") for n in ("spx_vix", "equities", "treasury_par", "spy_options")) and all(present(f"data/{n}.csv") for n in ("shiller", "french_monthly", "fundamentals")))
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    if PY: c.route("https://cdn.jsdelivr.net/pyodide/**", lambda r: r.fulfill(path=os.path.join(PY, r.request.url.split("/full/")[1]), headers={"Access-Control-Allow-Origin": "*", "Content-Type": "application/wasm" if r.request.url.endswith("wasm") else "text/javascript" if r.request.url.endswith("js") else "application/octet-stream"}))
    pg = c.new_page(); pg.on("pageerror", lambda e: errors.append(str(e))); pg.on("console", lambda m: m.type == "error" and errors.append(m.text)); go = lambda r, ms=700: (pg.evaluate("location.hash=" + json.dumps(r)), pg.wait_for_timeout(ms))
    pg.goto(base); pg.wait_for_selector(".mast h1"); pg.wait_for_function("navigator.serviceWorker.ready.then(()=>true)", timeout=20000); check("storage is explained", "Saved in this browser" in pg.inner_text("#nav footer"))
    ids = pg.evaluate("async()=>{const m=await import('./content/curriculum.js'); return [m.PATH,m.CASES.map(c=>c.id),m.LABS.map(l=>l.id)]}")
    for r in "desk curriculum studio research projects data library validation guide".split() + ["lesson-" + x for x in ids[0]] + ["case-" + x for x in ids[1]] + ["lab-" + x for x in ids[2]]: go(r); t = pg.inner_text("main"); check("renders " + r, len(t) > 120 and not re.search(r"failed to draw|Missing figure|could not (be opened|start)|NaN %|\[object", t), t[:200])
    for l in ids[2]:
        go("lab-" + l, 1000)
        for v in range(max(1, pg.locator(".lab .seg button").count())):
            if pg.locator(".lab .seg button").count(): pg.locator(".lab .seg button").nth(v).click(); pg.wait_for_timeout(300)
            check(f"open lab {l} {v}: checks hold", pg.locator(".lab .checks .no").count() == 0, pg.inner_text(".lab .checks")); check(f"open lab {l} {v}: numbers", "NaN" not in pg.inner_text(".lab .outs") and "undefined" not in pg.inner_text(".lab .outs"))
    go("lesson-implied-volatility", 1200); check("missing data are explained in figures", "not included in the online version" in pg.inner_text("main"))
    res = {}
    for r in ("lesson-portfolio-theory", "lesson-implied-volatility"): go(r, 900); res[r] = pg.evaluate("async()=>{const o=[]; for(const c of document.querySelectorAll('[data-py]')){const r=await c._run(); o.push(r.error||'')} return o}")
    check("Python runs from the CDN", res["lesson-portfolio-theory"] and not any(res["lesson-portfolio-theory"]), res["lesson-portfolio-theory"]); check("Python explains missing data", any("data pack" in e or "not included" in e for e in res["lesson-implied-volatility"]), res["lesson-implied-volatility"][:1])
    D = os.path.join(here, "..", "app", "data"); pack = os.path.join(here, "..", "dist", "pack-test.json"); json.dump({"app": "filtration-data", "data": {n: {"csv": open(os.path.join(D, n + ".csv")).read(), "note": "test"} for n in ("spx_vix", "spy_options", "equities", "treasury_par")}}, open(pack, "w"))
    go("data", 900); pg.set_input_files("#pack-file", pack); pg.wait_for_timeout(2500); os.remove(pack); check("a data pack is accepted", pg.inner_text("main").count("Imported") >= 4, pg.inner_text("main")[-900:]); go("lab-risk", 1500); check("and used by the laboratories", "Open version" not in pg.inner_text("main")); go("lesson-implied-volatility", 900); e = pg.evaluate("async()=>{const o=[]; for(const c of document.querySelectorAll('[data-py]')){const r=await c._run(); o.push(r.error||'')} return o}"); check("and by Python", not any(e), e)
    pg.wait_for_timeout(1500); n_err = len(errors); c.set_offline(True); pg.reload(); pg.wait_for_selector(".mast h1", timeout=15000); go("lesson-garch", 1000); check("works without internet", "Calm follows calm" in pg.inner_text("main")); go("lab-stochastic", 1000); check("laboratories work without internet", pg.locator(".lab .checks li").count() > 1); r = pg.evaluate("async()=>{try{return await __F.Py.run('import numpy as np\\nprint(np.arange(3).sum())','x',{out(){}})}catch(e){return {error:e.message}}}"); check("Python works without internet after its first use", not r.get("error"), r)
    errs = [e for e in errors[:n_err] if "api/info" not in e and "404" not in e]; check("no errors", not errs, errs[:5]); b.close()
finally: srv.shutdown()
print(f"{ok} passed, {len(bad)} failed"); json.dump({"passed": ok, "total": ok + len(bad)}, open(os.path.join(here, "public.json"), "w")); sys.exit(bool(bad))
