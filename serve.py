#!/usr/bin/env python3
"""Filtration local server for macOS, Linux, or Windows with Python. Standard library only.

  python serve.py [port] [--no-browser]

Listens on localhost only, serves the app folder, and keeps your work in the userdata folder.
"""
import datetime, functools, http.server, json, os, re, shutil, socket, sys, threading, urllib.request, webbrowser
if sys.version_info < (3, 8): sys.exit("Filtration needs Python 3.8 or later. You have " + sys.version.split()[0])
root = os.path.dirname(os.path.abspath(__file__)); app = os.path.join(root, "app")
userdata = os.environ.get("FILTRATION_USERDATA", os.path.join(root, "userdata")); docs, backups = os.path.join(userdata, "docs"), os.path.join(userdata, "backups")
can_store = True

def prepare():
    """Create the data folders and one automatic copy per day, keeping the newest fourteen."""
    global can_store
    try:
        os.makedirs(docs, exist_ok=True); os.makedirs(backups, exist_ok=True); today = os.path.join(backups, datetime.date.today().isoformat())
        if not os.path.exists(today) and any(f.endswith(".json") for f in os.listdir(docs)): shutil.copytree(docs, today)
        for old in sorted(os.listdir(backups), reverse=True)[14:]: shutil.rmtree(os.path.join(backups, old), ignore_errors=True)
    except OSError: can_store = False; print("This folder is read-only, so your work will be saved in the browser only.")

class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript", ".wasm": "application/wasm", ".md": "text/plain; charset=utf-8", ".py": "text/plain; charset=utf-8", ".json": "application/json", ".woff2": "font/woff2", ".whl": "application/zip", ".webmanifest": "application/manifest+json"}
    protocol_version = "HTTP/1.1"
    def end_headers(self): self.send_header("Cache-Control", "no-cache"); self.send_header("X-Content-Type-Options", "nosniff"); super().end_headers()
    def log_message(self, *a): pass
    def reply(self, code, body, kind="application/json; charset=utf-8"):
        b = body.encode() if isinstance(body, str) else body; self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(b))); self.end_headers()
        if self.command != "HEAD": self.wfile.write(b)
    def local(self):  # refuses requests that reached us under another host name
        if self.headers.get("Host") in (f"localhost:{self.server.server_port}", f"127.0.0.1:{self.server.server_port}"): return True
        self.close_connection = True; self.reply(403, "Forbidden", "text/plain"); return False
    def do_HEAD(self): self.local() and super().do_HEAD()
    def do_GET(self):
        if not self.local(): return
        p = self.path.split("?")[0]
        if "\\" in p or "%5c" in p.lower(): return self.reply(404, "Not found", "text/plain")       # a backslash is a folder separator on Windows
        if p == "/api/info": return self.reply(200, json.dumps({"app": "filtration", "server": "python", "pyodide": os.path.exists(os.path.join(app, "vendor", "pyodide", "pyodide-lock.json")), "store": can_store, "folder": userdata}, separators=(",", ":")))
        if p == "/api/docs" and can_store:
            out = []
            for f in sorted(os.listdir(docs)):
                if f.endswith(".json"):
                    with open(os.path.join(docs, f), encoding="utf-8") as h: t = h.read()
                    if t.startswith("{") and t.endswith("}"): out.append(json.dumps(f[:-5]) + ":" + t)
            return self.reply(200, "{" + ",".join(out) + "}")
        super().do_GET()
    def do_PUT(self):
        if not self.local(): return
        m = re.fullmatch(r"/api/doc/([A-Za-z0-9_-]{1,100})", self.path); n = int(self.headers.get("Content-Length") or 0)
        # the custom header cannot be sent by other websites without a permission check that this server never grants
        if not (m and can_store and self.headers.get("X-Filtration") == "1" and 2 <= n <= 30 << 20): self.close_connection = True; return self.reply(400, "Bad request", "text/plain")
        path = os.path.join(docs, m[1] + ".json")
        with open(path + ".tmp", "wb") as h: h.write(self.rfile.read(n))
        os.replace(path + ".tmp", path); self.reply(200, '{"ok":true}')

def running(port):
    try: return b'"app":"filtration"' in urllib.request.urlopen(f"http://localhost:{port}/api/info", timeout=1.5).read()
    except Exception: return False

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]; first = int(args[0]) if args else 8765; show = "--no-browser" not in sys.argv; server = None
    if not os.path.exists(os.path.join(app, "index.html")): sys.exit("The app folder is missing. Extract the whole ZIP file first.")
    for port in range(first, first + 10):
        if running(port): print(f"Filtration is already running at http://localhost:{port}"); show and webbrowser.open(f"http://localhost:{port}"); sys.exit()
        try: server = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=app)); break
        except OSError: continue
    if not server: sys.exit(f"Ports {first} to {first + 9} are all in use. Close other local servers and try again.")
    try:                                                                       # Windows tries the IPv6 form of localhost first
        class Six(http.server.ThreadingHTTPServer): address_family = socket.AF_INET6
        threading.Thread(target=Six(("::1", port), functools.partial(Handler, directory=app)).serve_forever, daemon=True).start()
    except OSError: pass
    prepare(); print(f"\n  Filtration is running at http://localhost:{port}"); can_store and print(f"  Your work is saved in {userdata}"); print("  Press Ctrl+C to stop.\n", flush=True)
    if show: webbrowser.open(f"http://localhost:{port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass
