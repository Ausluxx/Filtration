"""Writes studio/<project>/ with a starting file, pytest tests and a reference solution for every build project.  python tools/export_studio.py"""
import json, os, re, shutil
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); out = os.path.join(root, "studio")
B = json.loads(re.search(r"export const BUILDS = (.*);\n$", open(os.path.join(root, "app/content/builds.js"), encoding="utf-8").read(), re.S)[1])
shutil.rmtree(out, ignore_errors=True)
w = lambda p, s: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, "w", encoding="utf-8", newline="\n").write(s))
for b in B:
    m = b["id"].replace("-", "_"); d = os.path.join(out, b["id"]); tests = ""
    for s in b["stages"]: k = re.sub(r"\W+", "_", s["t"].lower()); body = re.sub(r"^def test_", f"def test_{k}_", s["tests"], flags=re.M); tests += f"\n\n# ---- {s['t']}: {s['why']}\n{body}"
    w(f"{d}/{m}.py", b["starter"]); w(f"{d}/solution/{m}.py", b["solution"]); w(f"{d}/test_{m}.py", f'"""Run in this folder:  pytest -x     (add  -k {re.sub(chr(92) + "W+", "_", b["stages"][0]["t"].lower())}  for the first stage only)"""\nfrom {m} import *\n{tests}')
    w(f"{d}/benchmark.py", f'"""Compares your module with the library of the app:  python benchmark.py"""\nimport os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app", "py"))\nfrom {m} import *\n\n{b["bench"]}')
    w(f"{d}/README.md", f"# {b['t']}\n\n{b['d']}\n\nTime: {b['hours']}. Lessons: {', '.join(b['lessons'])}.\n\n" + "\n".join(f"{i}. **{s['t']}.** {s['why']}" for i, s in enumerate(b["stages"], 1)) + f"\n\nWrite in `{m}.py`. Test with `pytest -x`. When everything passes, run `python benchmark.py`. The folder `solution` holds a reference: open it last.\n")
w(f"{out}/README.md", "# Build from scratch\n\nEach folder is one project. The same projects run inside the app under *Coding studio*.\n\n" + "\n".join(f"- [{b['t']}]({b['id']}/README.md), {b['hours']}" for b in B) + "\n\nInstall once with `pip install -r ../requirements.txt pytest`.\n"); print(len(B), "projects written")
