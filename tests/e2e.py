"""End-to-end test in Chromium against the local server: real Python kernel, grading, study tools, persistence, responsive layout.
  python tests/e2e.py [--pyodide DIR]
Uses Python from app/vendor/pyodide if it is there. DIR (an unpacked Pyodide 0.29.5 release) replaces the download otherwise."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, ".."); PY = sys.argv[sys.argv.index("--pyodide") + 1] if "--pyodide" in sys.argv else None
port = 8791; ud = tempfile.mkdtemp(); srv = subprocess.Popen([sys.executable, os.path.join(root, "serve.py"), str(port), "--no-browser"], stdout=subprocess.DEVNULL, env=dict(os.environ, FILTRATION_USERDATA=ud)); time.sleep(1)
base = f"http://localhost:{port}/"; ok, bad, errors = 0, [], []
def check(name, cond, info=""):
    global ok
    if cond: ok += 1
    else: bad.append(name); print("FAIL", name, str(info)[-300:], flush=True)
names = lambda d: sorted(f[:-3] for f in os.listdir(os.path.join(root, "app/content", d)))
LESSONS, CASES, LABS = names("lessons"), names("cases"), names("labs")
PAGES = "desk curriculum revision notes problems assessment record labs studio notebooks research disciplines projects data library validation guide".split()
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    def wire(c):
        if PY: c.route("https://cdn.jsdelivr.net/pyodide/**", lambda r: r.fulfill(path=os.path.join(PY, r.request.url.split("/full/")[1])))
    wire(ctx); pg = ctx.new_page(); pg.on("pageerror", lambda e: errors.append(str(e))); pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
    def go(r, ms=500): pg.evaluate(f"location.hash={json.dumps(r)}"); pg.wait_for_timeout(ms)
    pg.goto(base); pg.wait_for_selector(".mast h1"); check("first visit shows the desk", "coin toss" in pg.inner_text(".mast h1"))
    # every page renders
    for r in PAGES + [f"lesson-{x}" for x in LESSONS] + [f"case-{x}" for x in CASES if x != "disciplines"] + [f"lab-{x}" for x in LABS] + ["build-option-pricer", "build-curve-kit"]:
        go(r, 700); check("renders " + r, len(pg.inner_text("main")) > 120 and not pg.query_selector(".katex-error") and not re.search(r"failed to draw|Missing figure|could not be opened|\[object", pg.inner_text("main")), pg.inner_text("main")[:200])
    # laboratories: move every slider to its ends, checks must hold or be explained
    for l in LABS:
        go("lab-" + l, 900); views = max(1, len(pg.query_selector_all(".lab .seg button")))
        for v in range(views):
            if views > 1: pg.query_selector_all(".lab .seg button")[v].click(); pg.wait_for_timeout(300)
            check(f"lab {l} view {v}: default checks hold", len(pg.query_selector_all(".lab .checks .no")) == 0, [e.inner_text() for e in pg.query_selector_all(".lab .checks li")])
            n = len(pg.query_selector_all(".lab > .ctl input[type=range]"))
            for i in range(n):
                for end in ("max", "min"):
                    before = len(errors); pg.evaluate("([i,e])=>{const r=document.querySelectorAll('.lab > .ctl input[type=range]')[i]; if(!r) return; r._v ??= r.value; r.value=r[e]; r.dispatchEvent(new Event('input'))}", [i, end]); pg.wait_for_timeout(60)
                    txt = pg.inner_text(".lab .outs"); check(f"lab {l} view {v} slider {i} {end}", len(errors) == before and "NaN" not in txt and "undefined" not in txt, (errors[before:], re.findall(r".{20}(?:NaN|undefined).{20}", txt)))
                pg.evaluate("i=>{const r=document.querySelectorAll('.lab > .ctl input[type=range]')[i]; if(!r) return; r.value=r._v; r.dispatchEvent(new Event('input'))}", i)
    # Python: every runnable cell on every page, in the browser kernel
    cells = 0
    for r in [f"lesson-{x}" for x in LESSONS] + [("" if x == "disciplines" else "case-") + x for x in CASES] + [f"lab-{x}" for x in LABS] + ["validation"]:
        go(r, 800); res = pg.evaluate("""async()=>{const out=[]; for(const c of document.querySelectorAll('[data-py]')){const r=await c._run(); out.push([c.dataset.title,r.error||'',c.querySelector('.out').innerText.length+(r.figs||[]).length]);} return out}""")
        for t, e, n in res: cells += 1; check(f"python {r} | {t}", not e and n >= 0, e)
        if r == "validation": check("in-browser property checks hold", "FAILS" not in pg.inner_text("main .out") and pg.inner_text("main .out").count("holds |") == 7, pg.inner_text("main .out"))
    # grading: every model solution passes and every starter fails, inside the app
    ex = pg.evaluate("async()=>{const m=await import('./content/questions.js'); return m.ALL.filter(q=>q.t==='code').map(q=>q.id)}")
    for i in ex:
        s = pg.evaluate("async i=>{const m=await import('./content/questions.js'),q=m.byId[i],P=__F.Py,ok=r=>!r.error&&r.tests.length>0&&r.tests.every(t=>t[1]); return [ok(await P.grade(q.sol,q.tests)),ok(await P.grade(q.starter,q.tests))]}", i); check("grading " + i, s == [True, False], s)
    # answering questions
    go("exercise-pr1"); pg.click(".opt[data-i='1'] input"); pg.click("text=Check"); check("wrong answer is marked wrong", "Not yet" in pg.inner_text("main")); pg.click(".opt[data-i='0'] input"); pg.click("text=Check"); check("right answer is marked right", "Correct" in pg.inner_text(".fb"))
    def answer(i, s): go("exercise-" + i, 350); pg.fill("#a-" + i, s); pg.click("main >> text=Check"); return pg.inner_text(".fb").split("\n")[0]
    check("algebra: equivalent form accepted", answer("pr6", "(d-1)/(d-u)") == "Correct"); check("algebra: wrong form rejected", answer("pr6", "(1-d)/(u+d)") == "Not yet"); check("algebra: unknown name explained", "could not read" in answer("pr6", "(1-x)/(u-d)"))
    check("algebra: implicit product", answer("it4", "2m S^2 + s^2 S^2") == "Correct"); check("number: expression accepted", answer("rv4", "exp(0.065)") == "Correct"); check("number: median trap rejected", answer("rv4", "1.0202") == "Not yet"); check("normal cdf in answers", answer("bs6", "N(d2)/exp(r*T)") == "Correct")
    # open question
    go("exercise-pr9"); pg.fill("main textarea", "Defaults are not independent because they share a common factor such as a recession, so the binomial tail is far too small."); pg.click("text=Mark my answer"); check("rubric opens after writing", "Tick a point" in pg.inner_text("main"))
    # stop button
    go("notebooks"); pg.click("text=New notebook"); pg.wait_for_selector(".cell"); nb = pg.evaluate("location.hash"); ed = lambda s: pg.evaluate("s=>document.querySelector('.CodeMirror').CodeMirror.setValue(s)", s)
    ed("while True: pass"); pg.click(".cell >> text=Run"); pg.wait_for_timeout(1500); pg.click(".cell >> text=Stop"); pg.wait_for_timeout(400); check("a runaway cell can be stopped", "Stopped" in pg.inner_text(".out"))
    ed("import pandas as pd, statsmodels.api as sm\nimport matplotlib.pyplot as plt\nplt.plot([1,2,3]); print('hello')\npd.DataFrame({'a':[1,2]})"); pg.click(".cell >> text=Run"); pg.wait_for_selector(".out table", timeout=120000); check("print, table, figure and statsmodels", "hello" in pg.inner_text(".out") and pg.query_selector(".out img") is not None)
    ed("x = 1\ny = x +* 2"); pg.click(".cell >> text=Run"); pg.wait_for_selector(".out pre.err"); check("syntax errors point to the line", "line 2" in pg.inner_text(".out")); ed("def f(v):\n    return v / 0\nf(1)"); pg.click(".cell >> text=Run"); pg.wait_for_timeout(500); t = pg.inner_text(".out"); check("tracebacks show only your code", "ZeroDivisionError" in t and "_run" not in t, t)
    pg.fill("input[aria-label='Notebook title']", "Persistence test"); pg.wait_for_timeout(1000)
    with pg.expect_download() as d: pg.click("text=Export .ipynb")
    j = json.load(open(d.value.path())); check("export is a valid notebook", j["nbformat"] == 4 and any(c["cell_type"] == "code" for c in j["cells"]))
    # notes, bookmark, project
    go("lesson-gbm", 900); pg.click("h2 >> text=Bookmark"); pg.click("h2 >> text=Note"); pg.fill("#note-text", "Drag is $\\sigma^2/2$"); pg.wait_for_timeout(900); pg.click(".box >> text=Done")
    go("projects"); pg.click("text=Start this one >> nth=0"); pg.wait_for_selector("#p-hypothesis"); pg.fill("#p-hypothesis", "They will disagree on vega"); pg.fill("#p-log", "First attempt"); pg.click("main >> text=Add"); pg.wait_for_timeout(700); pr = pg.evaluate("location.hash")
    # reading progress and revision
    go("lesson-probability", 900); h = pg.evaluate("document.documentElement.scrollHeight")
    for y in range(0, h, 500): pg.evaluate(f"scrollTo(0,{y})"); pg.wait_for_timeout(35)
    # reload everything from storage
    pg.goto(base + "#desk"); pg.reload(); pg.wait_for_selector(".mast h1"); pg.wait_for_timeout(400); check("desk resumes the last lesson", "Probability" in pg.inner_text("main") and "You stopped at" in pg.inner_text(".mast"), pg.inner_text(".mast")); check("revision cards unlocked", "to revise" in pg.inner_text("main"))
    go("notes"); check("note and bookmark persist", "Drag is" in pg.inner_text("main") and "Geometric Brownian" in pg.inner_text("main")); go(nb[1:]); check("notebook persists", pg.input_value("input[aria-label='Notebook title']") == "Persistence test"); go(pr[1:]); check("project persists", pg.input_value("#p-hypothesis").startswith("They will"))
    go("revision"); pg.click(".rev li:has-text('card') button"); pg.click("text=Show the answer"); n0 = pg.inner_text("main").split(" due")[0].split()[-1]; pg.click("text=/^Good/"); pg.wait_for_timeout(200); check("grading a card removes it from today", int(pg.inner_text("main").split(" due")[0].split()[-1]) == int(n0) - 1)
    go("record"); check("record shows first-attempt accuracy", "Right first time" in pg.inner_text("main")); go("assessment"); pg.click("text=Begin"); check("assessment starts", "Question 1 of" in pg.inner_text("main"))
    while pg.locator("main button", has_text="Skip").count(): pg.click("main button:text-is('Skip')"); pg.wait_for_timeout(120)
    check("assessment reports a result", "correct" in pg.inner_text("main h2"))
    # derivation mode
    go("lesson-ito", 700); pg.click("text=Work it yourself >> nth=0"); a = pg.evaluate("[...document.querySelectorAll('.derive')[0].querySelectorAll('li')].filter(x=>!x.hidden).length"); pg.click(".derive >> text=/^Check: show step/"); check("derivation reveals step by step", a == 1 and pg.evaluate("[...document.querySelectorAll('.derive')[0].querySelectorAll('li')].filter(x=>!x.hidden).length") == 2)
    # backup round trip into a clean browser
    go("data")
    with pg.expect_download() as d: pg.click("text=Export backup")
    path = d.value.path(); c2 = b.new_context(); wire(c2); q = c2.new_page(); q.goto(base + "#data"); q.wait_for_selector("#bk-file", state="attached"); q.set_input_files("#bk-file", path); q.wait_for_timeout(600); q.evaluate("location.hash='notes'"); q.wait_for_timeout(400); check("backup restores in a clean browser", "Drag is" in q.inner_text("main"))
    c2.close()
    # prerequisites, tests of prior knowledge, recommendations
    c4 = b.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True); wire(c4); s = c4.new_page(); s.on("pageerror", lambda e: errors.append(str(e))); s.on("console", lambda m: m.type == "error" and errors.append(m.text))
    s.goto(base); s.wait_for_selector(".mast h1"); s.evaluate("async()=>{for(const [k] of __F.S.list('').map(d=>[d.key])) __F.S.del(k)}"); s.wait_for_timeout(300)
    g = lambda r, ms=500: (s.evaluate("location.hash=" + json.dumps(r)), s.wait_for_timeout(ms)); right = """async()=>{const m=await import('./content/questions.js'); const e=document.querySelector('main .q'); if(!e) return ''; const q=m.byId[e.id.slice(2)]; if(q.t==='mc'){e.querySelector('.opt[data-i="0"] input').click()} else {const i=e.querySelector('input.in'); i.value=q.t==='num'?String(q.a):(typeof q.ref==='string'?q.ref:q.show)} [...e.querySelectorAll('button')].find(b=>b.textContent==='Check').click(); return q.id}"""
    g("desk"); check("a new learner starts at the first lesson of the path", "Python as a language" in s.inner_text(".mast")); g("lesson-ito", 900); check("assessment waits for the prerequisites", s.locator(".gate").count() == 1 and s.locator("main .q").count() == 0)
    s.click(".gate >> text=/Take the check/"); n = 0
    while s.locator("main .gate .q").count() and n < 9: s.evaluate(right.replace("main .q", "main .gate .q")); s.wait_for_timeout(120); n += 1
    check("a passed check opens the assessment", n == 4 and "in place" in s.inner_text(".gate"), (n, s.inner_text(".gate"))); s.click("text=Open the assessment"); check("the questions appear", s.locator("main .q").count() >= 8)
    g("lesson-gbm", 800); check("not shown yet is said", "Not yet" in s.inner_text(".obj")); g("lesson-python-core", 800); s.click("text=I know this lesson: test me"); n = 0
    while s.locator(".obj .q").count() and n < 9: s.evaluate(right.replace("main .q", ".obj .q")); s.wait_for_timeout(120); n += 1
    check("knowing a lesson can be shown by a test", "5 of 5" in s.inner_text(".obj") or "4 of 4" in s.inner_text(".obj"), s.inner_text(".obj")); g("curriculum"); check("curriculum shows the state", "Shown by check" in s.inner_text("main")); g("desk"); check("the recommendation moves on", "Python as a language" not in s.inner_text(".mast h1"), s.inner_text(".mast h1"))
    s.evaluate("location.hash='curriculum'"); s.wait_for_timeout(300); s.select_option("#goal", "bs"); s.wait_for_timeout(300); check("a route shortens the plan", int(re.search(r"(\d+) lessons, about", s.inner_text(".route"))[1]) < 35); check("the route is remembered", s.evaluate("__F.C.goal().id") == "bs")
    # completing a lesson needs evidence, then a retest is scheduled
    g("lesson-eigen", 600); check("opening a lesson does not complete it", s.evaluate("__F.C.state('eigen')") in ("started", "later")); s.evaluate("async()=>{const m=await import('./content/questions.js'); for(const q of m.ALL.filter(q=>q.lesson==='eigen')) __F.A.record(q,true,'')}"); check("full evidence completes it", s.evaluate("__F.C.state('eigen')") == "done"); check("a retest is scheduled", s.evaluate("Math.round((__F.A.retests().eigen.due-Date.now())/864e5)") == 14)
    s.evaluate("()=>{const r=structuredClone(__F.A.retests()); r.eigen.due=1; __F.S.set('retests',r)}"); g("revision"); check("a due retest is offered", "Retest: Eigen" in s.inner_text("main")); s.click(".rev li:has-text('Retest') button")
    for _ in range(4): s.click("main >> text=I do not know"); s.wait_for_timeout(120)
    check("a failed retest returns in a week", "comes back in a week" in s.inner_text("main") and s.evaluate("Math.round((__F.A.retests().eigen.due-Date.now())/864e5)") == 7); check("a failed retest is recommended for repair", s.evaluate("__F.C.recommend().id+__F.C.recommend().kind") == "eigenrepair")
    # recall from memory
    s.evaluate("()=>{const p=structuredClone(__F.S.get('progress')); p.lessons.ito={seen:['a','b','c','d','e'],t:1}; __F.S.set('progress',p)}"); g("desk"); g("revision"); s.click(".rev li:has-text('From memory') button"); s.fill("main textarea", "$dX = a dt$"); s.click("text=Mark it"); k = s.locator("main .fb input[type=checkbox]").count(); check("recall shows marking points and a reference", k >= 4 and "Reference answer" in s.inner_text("main"))
    for i in range(k): s.locator("main .fb input[type=checkbox]").nth(i).check()
    check("all points suggest Good", "Good" in s.inner_text("main .btn.pri >> nth=0")); s.click("main .btn.pri:has-text('Good')"); s.wait_for_timeout(200); check("the recall task is scheduled", s.evaluate("Object.keys(__F.S.get('cards')).some(k=>k.startsWith('r-')&&__F.S.get('cards')[k].ivl===2)"))
    # study mode and highlights
    g("lesson-heston", 900); s.click("text=Study mode"); s.wait_for_timeout(300); check("study mode shows one chapter", s.evaluate("[...document.querySelectorAll('.ch')].filter(e=>e.offsetHeight).length") == 1 and not s.is_visible("#nav") and not s.is_visible(".mast")); s.click(".studybar >> text=Next"); s.wait_for_timeout(200); check("next chapter", "2 of" in s.inner_text(".studybar .pos")); s.keyboard.press("ArrowRight"); check("arrow keys move", "3 of" in s.inner_text(".studybar .pos")); s.click(".studybar >> text=A+"); check("text grows", s.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ts')").strip() == "1.12"); s.keyboard.press("Escape"); s.wait_for_timeout(200); check("escape leaves study mode", s.is_visible("#nav") and s.locator(".studybar").count() == 0)
    s.evaluate("()=>{const p=document.querySelector('.ch p'),r=new Range(); const w=document.createTreeWalker(p,4),t=w.nextNode(); r.setStart(t,0); r.setEnd(t,Math.min(40,t.length)); p.scrollIntoView(); getSelection().removeAllRanges(); getSelection().addRange(r)}"); s.wait_for_selector(".hlbar"); s.click(".hlbar >> text=Highlight with a note"); s.fill(".hlpop textarea", "Remember this"); s.click(".hlpop >> text=Save"); check("a highlight is painted", s.evaluate("CSS.highlights.get('noted').size") == 1); s.wait_for_timeout(1200); s.reload(); s.wait_for_selector(".ch"); s.wait_for_timeout(500); check("highlights survive a reload", s.evaluate("CSS.highlights.get('noted').size") == 1); g("notes"); check("highlights are listed with their note", "Remember this" in s.inner_text("main"))
    # build from scratch
    g("build-option-pricer", 600); s.click(".stages li:nth-child(1) button"); s.wait_for_selector("main .fb .no", timeout=120000); check("an empty module fails", "0 of" in s.inner_text("main .fb") or "did not run" in s.inner_text("main .fb"), s.inner_text("main .fb")); s.evaluate("async()=>{const {BUILDS}=await import('./content/builds.js'); document.querySelector('.CodeMirror').CodeMirror.setValue(BUILDS.find(b=>b.id==='option-pricer').solution)}")
    for i in (1, 2, 3): s.click(f".stages li:nth-child({i}) button"); s.wait_for_selector(f".stages li:nth-child({i}).ok_", timeout=60000)
    s.click("text=Run the benchmark"); s.wait_for_function("document.querySelector('main .box').innerText.includes('reference library')", timeout=60000); check("a finished build is compared with the library", "largest difference" in s.inner_text("main .box"))
    with s.expect_download() as d: s.click("text=Download the tests")
    check("tests can be downloaded for pytest", "from option_pricer import *" in open(d.value.path()).read())
    # report, own data, data pack
    g("projects"); s.click("text=New investigation"); s.wait_for_selector("#p-conclusion"); s.fill("#p-title", "My report"); s.fill("#p-model", "$y=a+bx$"); s.fill("#p-conclusion", "No effect."); s.wait_for_timeout(700)
    with s.expect_download() as d: s.click("text=Export as Markdown")
    t_ = open(d.value.path()).read(); check("the report holds all ten parts", all(f"## {x}" in t_ for x in ("Research question", "Hypothesis", "Dataset", "Methodology", "Mathematical model", "Implementation", "Validation", "Results", "Limitations", "Research conclusion")) and "No effect." in t_); s.click("text=Read it"); check("the report can be read", s.locator(".report .katex").count() == 1)
    f_ = os.path.join(ud, "My Data.csv"); open(f_, "w").write("date,x\n2020-01-01,1.5\n2020-01-02,2.5\n"); g("data", 800); s.set_input_files("#csv-file", f_); s.wait_for_timeout(900); check("a CSV file is imported", "my_data" in s.inner_text("main")); r_ = s.evaluate("async()=>{const P=__F.Py; return await P.run('import filtration as fl\\nprint(fl.load(\"my_data\").x.sum())','t',{out(){}} )}"); check("and loads in Python", not r_.get("error"), r_)
    with s.expect_download() as d: s.click("text=Export the data pack")
    pack = json.load(open(d.value.path())); check("the data pack holds the restricted files", sorted(pack["data"]) == ["equities", "spx_vix", "spy_options", "treasury_par"]); s.click("main >> text=Dark"); check("dark mode can be chosen", s.evaluate("getComputedStyle(document.body).backgroundColor") != "rgb(255, 255, 255)")
    s.wait_for_timeout(1600); check("work is written to disk", {"answers.json", "progress.json", "hl-lesson-heston.json"} <= set(os.listdir(os.path.join(ud, "docs"))), os.listdir(os.path.join(ud, "docs"))[:40]); c4.close()
    c5 = b.new_context(); wire(c5); q = c5.new_page(); q.goto(base + "#notes"); q.wait_for_selector(".mast h1"); q.wait_for_timeout(800); check("a second browser sees the same work", "Remember this" in q.inner_text("main")); c5.close()
    # small screens
    c3 = b.new_context(viewport={"width": 390, "height": 844}); m = c3.new_page(); m.goto(base)
    for r in PAGES + ["lesson-black-scholes", "lesson-implied-volatility", "lab-portfolio", "lab-risk", "lab-binomial", "case-factors", "lesson-heston", "lesson-portfolio-theory", "build-option-pricer"]: m.evaluate(f"location.hash='{r}'"); m.wait_for_timeout(800); w = m.evaluate("document.documentElement.scrollWidth-innerWidth"); check("no sideways scroll at 390px: " + r, w <= 0, w)
    m.click("#menu"); check("mobile menu opens", m.is_visible("#nav")); m.click("#nav >> text=Library"  if False else "#nav a[href='#library']"); m.wait_for_timeout(300); check("mobile menu closes after choosing", not m.is_visible("#nav"))
    check("no console or page errors", not errors, errors[:5]); b.close()
finally: srv.terminate(); shutil.rmtree(ud, ignore_errors=True)
print(f"{ok} passed, {len(bad)} failed; {cells} Python cells executed in the browser"); json.dump({"passed": ok, "total": ok + len(bad), "cells": cells}, open(os.path.join(here, "e2e.json"), "w")); sys.exit(bool(bad))
