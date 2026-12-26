"""Writes the three packages to dist/:  python tools/make_packages.py
  Filtration-Windows.zip      the complete desktop version with Python, source, notebooks, studio and tests. For you: contains licensed data
  filtration-repository.zip   what may go to GitHub
  filtration-website.zip      the built site for a host that accepts a dropped folder"""
import os, subprocess, sys, zipfile
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); dist = os.path.join(root, "dist"); os.makedirs(dist, exist_ok=True)
if not os.path.exists(os.path.join(root, "app", "vendor", "pyodide", "pyodide.js")): sys.exit("The bundled Python is missing. Run tools/vendor_pyodide.py first.")
for s in ("build_public.py", "export_repo.py"): subprocess.run([sys.executable, os.path.join(root, "tools", s)], check=True)
SKIP = {".git", "dist", "userdata", "__pycache__", ".pytest_cache", ".venv", "node_modules", ".ipynb_checkpoints"}
def pack(src, name, top, skip=frozenset()):
    out = os.path.join(dist, name)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for d, ds, fs in os.walk(src):
            ds[:] = sorted(x for x in ds if x not in skip and x != "__pycache__")
            for f in sorted(fs):
                if f.endswith(".pyc"): continue
                p = os.path.join(d, f); r = os.path.join(top, os.path.relpath(p, src)); i = zipfile.ZipInfo.from_file(p, r); i.compress_type = zipfile.ZIP_DEFLATED
                b = open(p, "rb").read()
                if f.endswith(".bat"): b = b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                if f.endswith(".sh"): i.external_attr = 0o100755 << 16
                z.writestr(i, b)
    print(name, f"{os.path.getsize(out) / 1e6:.1f} MB")
pack(root, "Filtration-Windows.zip", "Filtration", SKIP); pack(os.path.join(dist, "repository"), "filtration-repository.zip", "filtration", {".git", "dist", ".pytest_cache"}); pack(os.path.join(dist, "public"), "filtration-website.zip", "filtration-website")
