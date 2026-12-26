"""Builds the version that may be published:  python tools/build_public.py [output folder]     (default: dist/public)

It is a static site. It leaves out the datasets that may not be redistributed, the bundled Python (the browser gets it from the
jsDelivr CDN) and everything outside app/. The build stops if it finds restricted data or something that looks like a credential."""
import hashlib, json, os, re, shutil, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "dist", "public")); app = os.path.join(root, "app")
RESTRICTED = ["spx_vix", "equities", "treasury_par", "spy_options"]; OPEN = ["french_monthly", "fundamentals", "shiller"]
if os.path.exists(out):
    if not os.path.exists(os.path.join(out, "sw.js")) and os.listdir(out): sys.exit("The output folder is not empty and was not made by this script: " + out)
    shutil.rmtree(out)
shutil.copytree(app, out, ignore=lambda d, fs: [f for f in fs if f in ("__pycache__", ".DS_Store") or (os.path.abspath(d) == os.path.join(os.path.abspath(app), "vendor") and f == "pyodide") or (os.path.basename(d) == "data" and f[:-4] in RESTRICTED) or f == "builds.txt"])
json.dump(OPEN, open(os.path.join(out, "data", "index.json"), "w"))
files = sorted(os.path.relpath(os.path.join(d, f), out).replace(os.sep, "/") for d, _, fs in os.walk(out) for f in fs)
for f in files:
    if f.endswith((".woff2",)): continue
    s = open(os.path.join(out, f), encoding="utf-8").read()
    if any(f == f"data/{n}.csv" for n in RESTRICTED): sys.exit("restricted data in the build: " + f)
    if re.search(r"(api[_-]?key|apikey|secret|token)\s*[=:]\s*['\"][A-Za-z0-9_\-]{16,}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}", s, re.I) and not f.startswith("vendor/"): sys.exit("possible credential in " + f)
h = hashlib.sha256()
for f in files: h.update(f.encode()); h.update(open(os.path.join(out, f), "rb").read())
v = h.hexdigest()[:12]; p = os.path.join(out, "sw.js"); s = open(p).read(); assert "'filtration-dev'" in s and "const FILES = [];" in s
open(p, "w").write(s.replace("'filtration-dev'", f"'filtration-{v}'").replace("const FILES = [];", "const FILES = " + json.dumps(["./"] + [f for f in files if f != "sw.js"]) + ";"))
open(os.path.join(out, ".nojekyll"), "w").close(); shutil.copy(os.path.join(out, "index.html"), os.path.join(out, "404.html"))
open(os.path.join(out, "_headers"), "w").write("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: no-referrer\n  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://cdn.jsdelivr.net; worker-src 'self'; connect-src 'self' https://cdn.jsdelivr.net; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; font-src 'self'; frame-ancestors 'none'\n/vendor/*\n  Cache-Control: public, max-age=604800\n/sw.js\n  Cache-Control: no-cache\n")
print(f"{len(files)} files, {sum(os.path.getsize(os.path.join(out, f)) for f in files) / 1e6:.1f} MB, version {v}: {out}")
