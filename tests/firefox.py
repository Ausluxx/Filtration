"""The same app in a real Firefox, through Selenium.   python tests/firefox.py
Needs selenium, geckodriver and Firefox. Set FIREFOX to the program if it is not found."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from selenium import webdriver; from selenium.webdriver.common.by import By; from selenium.webdriver.common.keys import Keys; from selenium.webdriver.firefox.options import Options; from selenium.webdriver.firefox.service import Service
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, ".."); port = 8792; ud = tempfile.mkdtemp(); ok, bad = 0, []
srv = subprocess.Popen([sys.executable, os.path.join(root, "serve.py"), str(port), "--no-browser"], stdout=subprocess.DEVNULL, env=dict(os.environ, FILTRATION_USERDATA=ud)); time.sleep(1); base = f"http://localhost:{port}/"
def check(name, c, info=""):
    global ok
    if c: ok += 1
    else: bad.append(name); print("FAIL", name, str(info)[-300:], flush=True)
def browser(w=1280, h=900):
    o = Options(); o.add_argument("-headless"); o.add_argument(f"--width={w}"); o.add_argument(f"--height={h}")
    if os.environ.get("FIREFOX"): o.binary_location = os.environ["FIREFOX"]
    d = webdriver.Firefox(options=o, service=Service(os.environ.get("GECKODRIVER", shutil.which("geckodriver")))); d.set_script_timeout(300); d.implicitly_wait(0); return d
HOOK = "window.__err=window.__err||[]; if(!window.__h){window.__h=1; addEventListener('error',e=>__err.push(e.message)); addEventListener('unhandledrejection',e=>__err.push(String(e.reason))); const c=console.error; console.error=(...a)=>{__err.push(a.join(' ')); c(...a)}}"
d = browser()
try:
    print("Firefox", d.capabilities["browserVersion"], "on", d.capabilities["platformName"]); js = d.execute_script; ajs = lambda s, *a: d.execute_async_script("const done=arguments[arguments.length-1]; const A=arguments; (async()=>{" + s + "})().then(done,e=>done('ERR '+e.message))", *a)
    text = lambda s="main": js("return document.querySelector(arguments[0])?.innerText||''", s); click = lambda t, s="main": js("const e=[...document.querySelectorAll(arguments[1]+' button,'+arguments[1]+' a.btn')].find(b=>b.textContent.trim().startsWith(arguments[0])); e.click()", t, s)
    def go(r, s=.6): js("location.hash=arguments[0]", r); time.sleep(s)
    d.get(base); time.sleep(1.5); js(HOOK); check("opens", "coin toss" in text(".mast h1"))
    ids = ajs("const m=await import('./content/curriculum.js'); return [m.PATH,m.CASES.map(c=>c.id),m.LABS.map(l=>l.id)]")
    for r in "desk curriculum revision notes problems assessment record labs studio notebooks research disciplines projects data library validation guide build-curve-kit".split() + ["lesson-" + x for x in ids[0]] + ["case-" + x for x in ids[1]] + ["lab-" + x for x in ids[2]]:
        go(r, .75); t = text(); check("renders " + r, len(t) > 120 and not re.search(r"failed to draw|Missing figure|could not be opened|\[object", t) and not js("return document.querySelector('.katex-error')"), t[:200])
    # Python, one lesson per course and every library
    n = 0
    for r in ("lesson-eigen", "lesson-scipy-visual", "lesson-bonds", "lesson-sde", "lesson-black-scholes", "lesson-heston", "lesson-portfolio-theory", "lesson-machine-learning", "lesson-research-method", "case-factors"):
        go(r, 1); res = ajs("const o=[]; for(const c of document.querySelectorAll('[data-py]')){const r=await c._run(); o.push([c.dataset.title,r.error||''])} return o")
        for t, e in res: n += 1; check(f"python {r} | {t}", not e, e)
    s = ajs("const m=await import('./content/questions.js'),P=__F.Py,ok=r=>!r.error&&r.tests.length&&r.tests.every(t=>t[1]),o=[]; for(const q of m.ALL.filter(q=>q.t==='code').filter((_,i)=>i%6===0)) o.push([q.id,!!ok(await P.grade(q.sol,q.tests)),!!ok(await P.grade(q.starter,q.tests))]); return o"); [check("grading " + i, a and not b, (a, b)) for i, a, b in s]
    # answering, study mode, highlights
    go("exercise-pr1"); js("document.querySelector('.opt[data-i=\"0\"] input').click()"); click("Check"); check("answer is graded", "Correct" in text()); go("lesson-gbm", 1); click("Study mode", ".mast"); time.sleep(.4); check("study mode", js("return [...document.querySelectorAll('.ch')].filter(e=>e.offsetHeight).length") == 1); d.find_element(By.TAG_NAME, "body").send_keys(Keys.ARROW_RIGHT); time.sleep(.3); check("arrow key", "2 of" in text(".studybar")); d.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE); time.sleep(.3); check("escape", js("return !document.querySelector('.studybar')"))
    js("const p=document.querySelector('.ch p'),t=document.createTreeWalker(p,4).nextNode(),r=new Range(); r.setStart(t,0); r.setEnd(t,Math.min(30,t.length)); p.scrollIntoView(); getSelection().removeAllRanges(); getSelection().addRange(r)"); time.sleep(.6); check("selection offers a highlight", js("return !!document.querySelector('.hlbar')")); click("Highlight", ".hlbar"); check("highlight is painted", js("return CSS.highlights.get('mark').size") == 1)
    # a lab at its extremes
    for l in ids[2]:
        go("lab-" + l, 1.2)
        for v in range(max(1, js("return document.querySelectorAll('.lab .seg button').length"))):
            js("document.querySelectorAll('.lab .seg button')[arguments[0]]?.click()", v); time.sleep(.5); check(f"lab {l} {v}: checks hold", js("return document.querySelectorAll('.lab .checks .no').length") == 0, text(".lab .checks")); check(f"lab {l} {v}: numbers", "NaN" not in text(".lab .outs"))
    check("no page errors", js("return window.__err") == [], js("return window.__err")); time.sleep(1.5); d.quit()
    d = browser(420, 850); d.get(base + "#lesson-gbm"); time.sleep(2.5); js = d.execute_script; check("another Firefox profile sees the work from disk", js("return CSS.highlights.get('mark').size") == 1); check("no sideways scroll on a narrow window", js("return document.documentElement.scrollWidth<=innerWidth"))
finally:
    try: d.quit()
    except Exception: pass
    srv.terminate(); shutil.rmtree(ud, ignore_errors=True)
print(f"{ok} passed, {len(bad)} failed; {n} Python cells"); json.dump({"passed": ok, "total": ok + len(bad)}, open(os.path.join(here, "firefox.json"), "w")); sys.exit(bool(bad))
