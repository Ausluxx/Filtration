"""Writes notebooks/*.ipynb from the lesson, case and laboratory sources.  python tools/export_notebooks.py"""
import json, os, re
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); out = os.path.join(root, "notebooks"); os.makedirs(out, exist_ok=True)
cur = open(os.path.join(root, "app", "content", "curriculum.js"), encoding="utf-8").read(); PATH = re.findall(r"'([\w-]+)'", re.search(r"export const PATH = \[(.*?)\]", cur, re.S)[1])
COURSE = {l: (int(n), i + 1) for n, ls in re.findall(r"\{ n: (\d), .*?lessons: \[(.*?)\]", cur) for i, l in enumerate(re.findall(r"'([\w-]+)'", ls))}
SETUP = 'import os, sys\nroot = os.path.abspath("..")                       # the project folder\nsys.path.insert(0, os.path.join(root, "app", "py"))   # makes `import filtration` work\n%matplotlib inline'
MACROS = {r"\E": r"\mathbb{E}", r"\P": r"\mathbb{P}", r"\Q": r"\mathbb{Q}", r"\F": r"\mathcal{F}", r"\N": r"\mathcal{N}", r"\R": r"\mathbb{R}", r"\Var": r"\operatorname{Var}", r"\Cov": r"\operatorname{Cov}", r"\dd": r"\mathrm{d}"}
def text(t):
    t = re.sub(r"^:::(fig|quiz|lab|code|table)\b.*$", "", t, flags=re.M); t = re.sub(r"^:::derive (.*)$", r"### \1", t, flags=re.M); t = re.sub(r"^-- (.*)$", r"**\1**\n", t, flags=re.M)
    t = re.sub(r"^:::\w+ ?(.*)$", lambda m: f"**{m[1]}**\n" if m[1] else "", t, flags=re.M); t = re.sub(r"^:::\s*$", "", t, flags=re.M); t = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", t); t = re.sub(r"^(#+) [^|\n]* \| ", r"\1 ", t, flags=re.M)
    for k, v in MACROS.items(): t = re.sub(re.escape(k) + r"(?![A-Za-z])", lambda m: v, t)
    return t.strip()
def cell(kind, src, i): return {"id": f"c{i}", "cell_type": kind, "metadata": {}, "source": src.splitlines(True), **({"execution_count": None, "outputs": []} if kind == "code" else {})}
def convert(path, name, title):
    s = open(path, encoding="utf-8").read()
    if s.startswith("---\n"): s = s[s.index("\n---\n", 3) + 5:].split("\n=== questions")[0]
    cells = [cell("markdown", f"# {title}", 0), cell("code", SETUP, 1)]; i = 0
    for m in re.finditer(r"^```python *(.*?)\n(.*?)^```$", s, re.S | re.M):
        t = text(s[i:m.start()]); i = m.end()
        if t: cells.append(cell("markdown", t, len(cells)))
        cells.append(cell("code", (f"# {m[1]}\n" if m[1] else "") + m[2].rstrip(), len(cells)))
    t = text(s[i:]); t and cells.append(cell("markdown", t, len(cells)))
    json.dump({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "cells": cells}, open(os.path.join(out, name + ".ipynb"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
C = os.path.join(root, "app", "content")
for f in os.listdir(out): f.endswith(".ipynb") and os.remove(os.path.join(out, f))
for l in PATH: c, k = COURSE[l]; convert(f"{C}/lessons/{l}.md", f"{c}-{k:02d}-{l}", l.replace("-", " ").capitalize())
for d, p in (("cases", "project"), ("labs", "lab")):
    for f in sorted(os.listdir(f"{C}/{d}")): convert(f"{C}/{d}/{f}", f"{p}-{f[:-3]}", f"{p.capitalize()}: {f[:-3].replace('-', ' ')}")
print(len([f for f in os.listdir(out) if f.endswith(".ipynb")]), "notebooks written")
