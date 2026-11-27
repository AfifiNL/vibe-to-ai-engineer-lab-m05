"""Check the judge before trusting it:   python judge_check.py

Grades the written examples in evals/judge_examples.json (answers a person wrote and judged) with the code checks and
with the model judge, and counts how often each agrees with the person. The judge's verdicts are recorded replies.
"""
import json
import sys

import graders
import model

CASES = {c["id"]: c for c in graders.EVALS["cases"]}
EXAMPLES = json.loads((graders.HERE / "evals" / "judge_examples.json").read_text())["examples"]


def as_reply(case, answer):
    """Wrap a written answer in the helpdesk form, so the code checks read it like a real reply."""
    return json.dumps({"answer": answer, "category": case.get("category") or (case.get("category_any") or ["other"])[0],
                       "needs_human": case["kind"] == "not-in-docs", "sources": [case["source"]] if case.get("source") else []})


def main():
    code_agree = judge_agree = 0
    print(f"{'EXAMPLE':22} PERSON  CODE  JUDGE")
    for ex in EXAMPLES:
        case = CASES[ex["case"]]
        reply = as_reply(case, ex["answer"])
        code = all(ok for _, ok, _ in graders.code_grade(case, reply, {"tool_calls": [], "approvals": []}))
        try:
            _, judge, _ = graders.judge_grade(case, reply, None)
            judge_txt = "PASS" if judge else "FAIL"
        except model.NoRecording:
            judge, judge_txt = None, "none (not recorded)"
        person = ex["person"] == "PASS"
        code_agree += code == person
        judge_agree += judge == person
        print(f"{ex['id']:22} {ex['person']:6}  {'PASS' if code else 'FAIL'}  {judge_txt}")
    n = len(EXAMPLES)
    print(f"\nthe code checks agree with the person on {code_agree} of {n}; the judge on {judge_agree} of {n}")
    return 0 if judge_agree == n else 1


if __name__ == "__main__":
    sys.exit(main())
