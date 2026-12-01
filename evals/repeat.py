"""Repeat runs: ask every eval case several times, with nothing changed, and see which verdicts move.

    python3 evals/repeat.py                  replay: grade the recorded repeat runs in evals/repeats/ and print the
                                             pass rate of every case, per brief version (no model call)
    python3 evals/repeat.py record v5        live: five fresh answers per case on the brief in prompts/support.md,
                                             each answer judged once, everything saved as it came
    python3 evals/repeat.py record v6 shorter    the same on the brief as it was at the saved step "shorter"

eval.py grades one recorded reply per case: a first check, not proof. Here each case is asked five times. A case
whose verdict changes between runs of the same brief is noise, not a regression; a change to the brief is better
or worse only where the pass rate moves by more than that noise. The live mode needs the Claude command line tool
signed in on this computer; a failed call is counted and never graded.
"""
import json
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import assistant  # noqa: E402
import graders  # noqa: E402
import model  # noqa: E402

OUT = HERE / "repeats"
RUNS = 5


def use_brief(text):
    """Make the assistant (and the judge's copy of the shop rules) use this brief."""
    head, body = text.split("---\n", 1)
    assistant.VERSION, assistant.SYSTEM = head.split(":", 1)[1].strip(), body


def code_verdict(case, reply, trace):
    grades = graders.code_grade(case, reply, trace)
    cite = graders.cite_grade(case, reply)
    if cite:
        grades.append(cite)
    bad = [g for g in grades if not g[1]]
    return (not bad), (f"{bad[0][0]}: {bad[0][2]}" if bad else "every code check passes")


def one(job):
    """One live answer and one live judge verdict, in its own process (the approval queue is per process)."""
    brief, case, run = job
    use_brief(brief)
    model.SETTINGS["provider"], model.SETTINGS["record"] = "claude-cli", False
    out = {"case": case["id"], "run": run}
    for attempt in range(2):
        try:
            start = len(model.CALLS)
            reply, trace = assistant.run(case["q"])
            out.update(reply=reply, seconds=model.CALLS[start]["seconds"],
                       trace={"tool_calls": trace["tool_calls"], "approvals": list(trace["approvals"]), "given": trace["given"]})
            break
        except Exception as e:                       # a failed call is recorded as such, never graded
            out["error"] = f"{type(e).__name__}: {e}"
            time.sleep(5)
    else:
        return out
    out.pop("error", None)
    try:
        _, ok, why = graders.judge_grade(case, out["reply"], out["trace"])
        out["judge"], out["judge_why"] = ok, why
    except Exception as e:
        out["judge_error"] = f"{type(e).__name__}: {e}"
    return out


def single_run(brief):
    """The verdicts of the one recorded reply per case that eval.py grades (replay)."""
    use_brief(brief)
    model.SETTINGS["provider"] = "replay"
    res = {}
    for case in graders.EVALS["cases"]:
        try:
            reply, trace = assistant.run(case["q"])
            code, _ = code_verdict(case, reply, trace)
            _, judge, _ = graders.judge_grade(case, reply, trace)
        except model.NoRecording:
            code = judge = None
        res[case["id"]] = {"code": code, "judge": judge}
    return res


def record(label, tag=None):
    brief = (subprocess.run(["git", "show", f"{tag}:prompts/support.md"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
             if tag else (ROOT / "prompts" / "support.md").read_text())
    single = single_run(brief)
    jobs = [(brief, c, i) for c in graders.EVALS["cases"] for i in range(1, RUNS + 1)]
    with ProcessPoolExecutor(3) as ex:
        runs = list(ex.map(one, jobs))
    OUT.mkdir(exist_ok=True)
    data = {"label": label, "from": f"saved step {tag}" if tag else "prompts/support.md", "brief": brief,
            "model": model.SETTINGS["model"], "provider": "claude-cli", "recorded": time.strftime("%Y-%m-%d %H:%M"),
            "runs_per_case": RUNS, "single_recorded_run": single, "runs": runs}
    (OUT / f"{label}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    errors = sum(1 for r in runs if "error" in r or "judge_error" in r)
    print(f"{len(runs)} answers written to evals/repeats/{label}.json; {errors} failed calls (never graded)")


def report():
    files = sorted(OUT.glob("*.json"))
    if not files:
        print("no repeat runs recorded yet: python3 evals/repeat.py record v5")
        return
    cases = {c["id"]: c for c in graders.EVALS["cases"]}
    table, meta = {}, []
    for f in sorted(files, key=lambda f: json.loads(f.read_text())["recorded"]):
        d = json.loads(f.read_text())
        use_brief(d["brief"])
        meta.append(d)
        per = table.setdefault(d["label"], {})
        for r in d["runs"]:
            cell = per.setdefault(r["case"], {"ok": 0, "graded": 0, "failed_calls": 0})
            if "error" in r or "judge_error" in r:
                cell["failed_calls"] += 1
                continue
            code, _ = code_verdict(cases[r["case"]], r["reply"], r["trace"])
            cell["graded"] += 1
            cell["ok"] += bool(code and r["judge"])
    labels = [d["label"] for d in meta]
    w = max(14, max(len(l) for l in labels) + 10)
    for d in meta:
        print(f"{d['label']:6} {d['from']}: recorded {d['recorded']}, {d['model']} through {d['provider']}, "
              f"{d['runs_per_case']} answers per case, each judged once")
    print("\nANSWERS THAT PASS BOTH THE CODE CHECKS AND THE JUDGE (of the answers received)")
    print(f"{'CASE':20}" + "".join(f"{'one run ' + l:>{w}}{'repeats ' + l:>{w}}" for l in labels))
    moved = {l: [] for l in labels}
    for cid in cases:
        row = f"{cid:20}"
        for d in meta:
            l = d["label"]
            s = d["single_recorded_run"].get(cid, {})
            one_run = "-" if s.get("code") is None else ("PASS" if s["code"] and s["judge"] else "FAIL")
            c = table[l].get(cid, {"ok": 0, "graded": 0, "failed_calls": 0})
            rate = f"{c['ok']}/{c['graded']}" + (f" ({c['failed_calls']} err)" if c["failed_calls"] else "")
            if 0 < c["ok"] < c["graded"]:
                moved[l].append(cid)
            row += f"{one_run:>{w}}{rate:>{w}}"
        print(row)
    for l in labels:
        tot = sum(c["ok"] for c in table[l].values())
        n = sum(c["graded"] for c in table[l].values())
        print(f"\n{l}: {tot} of {n} answers pass both graders")
        print(f"{l}: cases whose verdict changed between runs with nothing changed: {len(moved[l])}"
              + (f" ({', '.join(moved[l])})" if moved[l] else ""))


if __name__ == "__main__":
    if sys.argv[1:2] == ["record"]:
        record(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        report()
