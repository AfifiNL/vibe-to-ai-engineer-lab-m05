"""Run the eval set and grade every answer:   python eval.py

The eval set is evals/cases.json: each customer message with what a good answer must contain. Every answer is graded
twice: by the code checks (exact rules: form, category, phrases, citations) and by a model judge with a written rubric
(prompts/judge.md). Answers and verdicts are recorded real replies (settings.json "provider": "replay"), so the suite
gives the same result on every run. One recorded reply per message is a first check, not proof.
"""
import sys

import assistant
import graders
import model

CASES = graders.EVALS["cases"]


def run_case(case):
    """Ask one case; return (reply, trace, the model calls the answer needed)."""
    start = len(model.CALLS)
    try:
        reply, trace = assistant.run(case["q"])
    except model.NoRecording:
        return None, None, model.CALLS[start:]
    return reply, trace, model.CALLS[start:]


def grade(case):
    """Return a result dict for one case: code verdict, judge verdict, reasons, and the calls each needed."""
    reply, trace, calls = run_case(case)
    if reply is None:
        return {"id": case["id"], "missing": True, "code": False, "judge": False, "why": "no recorded reply for this exact prompt: record it first", "calls": calls, "judge_calls": []}
    grades = graders.code_grade(case, reply, trace)
    cite = graders.cite_grade(case, reply)
    if cite:
        grades.append(cite)
    bad = [g for g in grades if not g[1]]
    start = len(model.CALLS)
    try:
        _, judge_ok, judge_why = graders.judge_grade(case, reply, trace)
    except model.NoRecording:
        judge_ok, judge_why = False, "no recorded verdict for this exact answer: record it first"
    return {"id": case["id"], "code": not bad, "code_why": f"{bad[0][0]}: {bad[0][2]}" if bad else "every code check passes",
            "judge": judge_ok, "judge_why": judge_why, "calls": calls, "judge_calls": model.CALLS[start:]}


def main():
    results = [grade(c) for c in CASES]
    print(f"{'CASE':20} CODE  JUDGE  WHY")
    for r in results:
        if r.get("missing"):
            print(f"{r['id']:20} FAIL  FAIL   {r['why']}")
            continue
        why = r["code_why"] if not r["code"] else ("judge: " + r["judge_why"] if not r["judge"] else "")
        flag = "  <- they disagree" if r["code"] != r["judge"] else ""
        print(f"{r['id']:20} {'PASS' if r['code'] else 'FAIL'}  {'PASS' if r['judge'] else 'FAIL'}   {why}{flag}")
    n = len(results)
    code_ok = sum(r["code"] for r in results)
    judge_ok = sum(r["judge"] for r in results)
    split = [r["id"] for r in results if r["code"] != r["judge"]]
    print(f"\ncode checks pass {code_ok} of {n} cases; the judge passes {judge_ok} of {n}")
    print(f"they disagree on {len(split)}: {', '.join(split)}" if split else "they agree on every case")
    return 0 if code_ok == judge_ok == n else 1


if __name__ == "__main__":
    sys.exit(main())
