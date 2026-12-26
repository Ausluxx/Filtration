"""Every model solution must pass its tests, and every starter must fail at least one (otherwise the exercise checks nothing)."""
import json, os, sys, warnings, pytest
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "..", "app", "py")); warnings.simplefilter("ignore")
D = json.load(open(os.path.join(here, "exercises.json"))); EX, BENCH = D["ex"], D["bench"]
def results(code, tests):
    ns = {"__name__": "__main__", "SOURCE": code}
    try: exec(compile(code, "cell", "exec"), ns)
    except Exception as e: return {"load": repr(e)}
    T = dict(ns)
    try: exec(compile(tests, "tests", "exec"), T)
    except Exception as e: return {"tests": repr(e)}
    out = {}
    for k, fn in list(T.items()):
        if k.startswith("test_") and k not in ns:
            try: fn(); out[k] = None
            except Exception as e: out[k] = repr(e)
    return out
@pytest.mark.parametrize("e", EX, ids=[e["id"] for e in EX])
def test_solution_passes(e):
    r = results(e["sol"], e["tests"]); assert len(r) >= 2 and all(v is None for v in r.values()), r
@pytest.mark.parametrize("e", EX, ids=[e["id"] for e in EX])
def test_starter_fails(e):
    r = results(e["starter"], e["tests"]); assert any(v is not None for v in r.values()), "starter already passes"; print(e["id"], r)
@pytest.mark.parametrize("b", BENCH, ids=[b["id"] for b in BENCH])
def test_benchmark_runs(b, capsys):
    exec(compile(b["code"], b["id"], "exec"), {"__name__": "__main__"}); assert len(capsys.readouterr().out) > 20
