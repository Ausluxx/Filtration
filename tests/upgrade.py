"""Work made in version 1 must survive the move to this version.  python tests/upgrade.py <unpacked version 1 folder>"""
import functools, http.server, json, os, subprocess, sys, tempfile, threading, time
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); old = sys.argv[1]; ok, bad = 0, []
def check(n, c, info=""):
    global ok
    if c: ok += 1
    else: bad.append(n); print("FAIL", n, info)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 8794), functools.partial(Q, directory=os.path.join(old, "app"))).serve_forever, daemon=True).start()
srv = subprocess.Popen([sys.executable, os.path.join(here, "..", "serve.py"), "8795", "--no-browser"], stdout=subprocess.DEVNULL, env=dict(os.environ, FILTRATION_USERDATA=tempfile.mkdtemp())); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); a = b.new_page(); a.goto("http://localhost:8794/#lesson-gbm"); a.wait_for_selector(".q"); a.wait_for_timeout(800)
        # answer real questions in version 1: every multiple-choice question of the lesson, first option
        for q in a.locator(".q:has(input[type=radio])").all(): q.locator("input[type=radio]").first.click(); q.locator("button", has_text="Check").first.click()
        a.wait_for_timeout(400); a.evaluate("async () => { const S = await import('./js/store.js'); S.set('note-upgradetest', { title: 'From version 1', text: 'Kept from the old copy', lesson: 'gbm' }); }")
        dump = a.evaluate("async () => (await import('./js/store.js')).dump()"); print(len(dump["docs"]), "documents exported:", sorted(dump["docs"])[:12])
        f = tempfile.mktemp(".json"); json.dump(dump, open(f, "w"))
        n = b.new_page(); err = []; n.on("pageerror", lambda e: err.append(str(e))); n.goto("http://localhost:8795/#data"); n.wait_for_selector("input[type=file]", state="attached"); n.locator("input[type=file]").first.set_input_files(f); n.wait_for_timeout(1500)
        have = n.evaluate("async () => (await import('./js/store.js')).dump().docs"); check("every document arrives", all(k in have for k in dump["docs"]), [k for k in dump["docs"] if k not in have])
        n.reload(); n.wait_for_timeout(1000); n.evaluate("location.hash='#notes'"); n.wait_for_timeout(700); check("the note is shown", "From version 1" in n.inner_text("main"), n.inner_text("main")[:300])
        n.evaluate("location.hash='#record'"); n.wait_for_timeout(700); r = n.inner_text("main"); check("the attempts are in the record", "Concept\t3\t" in r, r[:400])
        n.evaluate("location.hash='#lesson-gbm'"); n.wait_for_timeout(1500); m = n.inner_text("main"); check("the lesson counts solved questions", " questions solved" in n.inner_text("body") and "0 of" not in [l for l in n.inner_text("body").splitlines() if "questions solved" in l][0], [l for l in n.inner_text("body").splitlines() if "questions solved" in l])
        for h in ("desk", "revision", "curriculum", "projects", "notebooks", "research"): n.evaluate(f"location.hash='#{h}'"); n.wait_for_timeout(500); check("page " + h, len(n.inner_text("main")) > 100)
        check("no errors", not err, err)
finally: srv.terminate()
print(f"{ok} passed, {len(bad)} failed"); sys.exit(bool(bad))
