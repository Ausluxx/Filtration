"""Compiles the lesson files into app/content/bank.js.   python tools/build_content.py

A lesson in the single-file format has a header between --- lines, the text, a line "=== questions", and blocks:
  ?mc id level tag        question / "* right answer" / "- wrong" x3 / "> explanation"
  ?num id tag | value | tolerance        question / "> explanation"           (value is a Python expression)
  ?expr id tag | a,b | reference         question / "> explanation"           (reference uses the same syntax as answers)
  ?code id level tag | title             question / ```starter / ```tests / ```sol / "! hint"
  ?open id tag            question / "* marking point" ... / "> model answer"
  ?card                   question / "> answer"
  ?recall title           task done from memory / "* marking point" ... / "> model answer"
The first ten lessons keep their questions in questions.js. Recall tasks for them live in content/recall.md.
"""
import glob, json, math, os, re, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); C = os.path.join(root, "app", "content"); LV = {"open": 5, "num": 2, "expr": 2}
def die(m): sys.exit("content error: " + m)
def parts(body):
    """split a block into question text, points (* or -), explanation (>), hint (!) and fenced code"""
    q, pts, why, hint, code, cur, mode = [], [], [], "", {}, None, "q"
    for l in body.strip("\n").split("\n"):
        if cur: 
            if l.startswith("```"): cur = None
            else: code[cur].append(l)
            continue
        m = re.match(r"```(starter|tests|sol)\s*$", l)
        if m: cur = m[1]; code[cur] = []; continue
        if mode != "why" and re.match(r"[*-] ", l): pts.append([l[0], l[2:]]); mode = "pts"; continue
        if l.startswith("> ") or l == ">": why.append(l[2:]); mode = "why"; continue
        if l.startswith("! "): hint = l[2:]; continue
        if mode == "why": why.append(l)
        elif mode == "pts" and l.strip(): pts[-1][1] += " " + l.strip()
        elif mode == "q": q.append(l)
    return "\n".join(q).strip(), pts, "\n".join(why).strip(), hint, {k: "\n".join(v) + "\n" for k, v in code.items()}
def blocks(text, lesson, where):
    Q, cards, rec = [], [], []
    for b in re.split(r"^(?=\?(?:mc|num|expr|code|open|card|recall)\b)", text, flags=re.M):
        if not b.strip(): continue
        head, _, body = b.partition("\n"); kind, _, rest = head[1:].partition(" "); f = [x.strip() for x in rest.split("|")]; q, pts, why, hint, code = parts(body); at = f"{where} {head}"
        if not q or (kind != "code" and not why): die(at + ": question or explanation missing")
        if kind == "card": cards.append(dict(id=f"c-{lesson}-n{len(cards)+1}", l=lesson, q=q, s=why)); continue
        if kind == "recall":
            if len(pts) < 2: die(at + ": needs marking points")
            rec.append(dict(id=f"r-{lesson}-{len(rec)+1}", l=lesson, title=rest.strip(), q=q, rubric=[p[1] for p in pts], s=why)); continue
        w = f[0].split(" "); id_ = w[0]
        if kind in ("mc", "code"): lv, tag = int(w[1]), " ".join(w[2:])
        else: lv, tag = LV[kind], " ".join(w[1:])
        if not tag: die(at + ": no tag")
        o = dict(id=id_, lv=lv, tag=tag, t=kind, q=q)
        if kind == "mc":
            if [p[0] for p in pts] != ["*", "-", "-", "-"]: die(at + ": needs one * and three -")
            o.update(o=[p[1] for p in pts], why=why)
        elif kind == "num": o.update(a=float(eval(f[1], {**vars(math), "Phi": lambda x: .5 * math.erfc(-x / 2**.5)})), tol=float(f[2]), why=why)
        elif kind == "expr": o.update(vars=[v.strip() for v in f[1].split(",")], ref=f[2], show=f[2], why=why)
        elif kind == "code":
            if set(code) != {"starter", "tests", "sol"}: die(at + ": needs starter, tests and sol")
            o.update(title=f[1], starter=code["starter"], tests=code["tests"], sol=code["sol"], hint=hint)
        else:
            if len(pts) < 3: die(at + ": needs three marking points")
            o.update(rubric=[p[1] for p in pts], sol=why)
        Q.append(o)
    return Q, cards, rec
META, QS, CARDS, REC = [], {}, [], []
for p in sorted(glob.glob(C + "/lessons/*.md")):
    s = open(p, encoding="utf-8").read(); id_ = os.path.basename(p)[:-3]
    if not s.startswith("---\n"): continue
    head, body = s[4:].split("\n---\n", 1); m = dict(re.match(r"(\w+):\s*(.*)", l).groups() for l in head.split("\n") if l.strip()); text, _, qs = body.partition("\n=== questions\n")
    for k in ("title", "mins", "sum", "pre", "out", "read"):
        if k not in m: die(f"{id_}: no {k}")
    for need in ("## Problem", "## Mathematics", "## Derivation", "## Worked example", "## Python", "## Validation", "## Interpretation", "## Limits", ":::quiz " + id_):
        if need not in text: die(f"{id_}: section missing: {need}")
    META.append(dict(kind="lesson", id=id_, t=m["title"], mins=int(m["mins"]), sum=m["sum"], pre=[x.strip() for x in m["pre"].split(",") if x.strip()], out=[x.strip() for x in m["out"].split(";")], read=[[y.strip() for y in x.split("~")] for x in m["read"].split("|")]))
    QS[id_], c, r = blocks(qs, id_, id_); CARDS += c; REC += r
    if len(QS[id_]) < 5: die(f"{id_}: only {len(QS[id_])} questions")
for sec in re.split(r"^=== ", open(C + "/recall.md", encoding="utf-8").read(), flags=re.M)[1:]:
    l, _, b = sec.partition("\n"); q, c, r = blocks(b, l.strip(), "recall.md " + l); REC += r; CARDS += c
ids = [q["id"] for v in QS.values() for q in v]
if len(ids) != len(set(ids)): die("duplicate ids " + str({i for i in ids if ids.count(i) > 1}))
open(C + "/bank.js", "w", encoding="utf-8").write("/* Generated by tools/build_content.py from the lesson files. Do not edit. */\nexport const META = " + json.dumps(META, ensure_ascii=False) + ";\nexport const BANK = " + json.dumps(QS, ensure_ascii=False) + ";\nexport const NEWCARDS = " + json.dumps(CARDS, ensure_ascii=False) + ";\nexport const RECALL = " + json.dumps(REC, ensure_ascii=False) + ";\n")
print(len(META), "single-file lessons,", len(ids), "questions,", len(CARDS), "cards,", len(REC), "recall tasks")

# --- build-from-scratch projects: one text file, compiled to builds.js
B = []
for sec in re.split(r"^=== ", open(C + "/builds.txt", encoding="utf-8").read(), flags=re.M)[1:]:
    head, _, body = sec.partition("\n"); id_, t, lv, hours, les = [x.strip() for x in head.split("|")]; p = re.split(r"^--- (.*)\n", body, flags=re.M); o = dict(id=id_, t=t, lv=int(lv), hours=hours, lessons=[x.strip() for x in les.split(",")], d=p[0].strip(), stages=[])
    for name, txt in zip(p[1::2], p[2::2]):
        if name.startswith("stage "): st, why = name[6:].split(" | "); o["stages"].append(dict(t=st, why=why, tests=txt))
        else: o[name.strip()] = txt
    if not {"starter", "solution", "bench"} <= set(o) or len(o["stages"]) < 3: die("build " + id_)
    B.append(o)
open(C + "/builds.js", "w", encoding="utf-8").write("/* Generated by tools/build_content.py from builds.txt. Do not edit. */\nexport const BUILDS = " + json.dumps(B, ensure_ascii=False) + ";\n"); print(len(B), "build projects,", sum(len(b["stages"]) for b in B), "stages")
