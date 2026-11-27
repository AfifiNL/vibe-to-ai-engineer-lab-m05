"""Run the eval set and grade every answer:   python eval.py

The eval set is evals/cases.json: each customer message with what a good answer must contain. Every answer is a
recorded real reply (settings.json "provider": "replay"), so the suite gives the same result on every run.
One recorded reply per message is a first check, not proof.
"""
import sys

import assistant
import graders
import model

CASES = graders.EVALS["cases"]


def run_case(case):
    """Ask one case; return (reply, trace, the model calls it needed)."""
    start = len(model.CALLS)
    try:
        reply, trace = assistant.run(case["q"])
    except model.NoRecording:
        return None, None, model.CALLS[start:]
    return reply, trace, model.CALLS[start:]


def main():
    passed = 0
    print(f"{'CASE':22} {'FROM':7} RESULT  WHY")
    for case in CASES:
        reply, trace, _ = run_case(case)
        if reply is None:
            print(f"{case['id']:22} {case['from']:7} FAIL    no recorded reply for this exact prompt: record it first")
            continue
        grades = graders.code_grade(case, reply, trace)
        bad = [g for g in grades if not g[1]]
        passed += not bad
        why = f"{bad[0][0]}: {bad[0][2]}" if bad else "every code check passes"
        print(f"{case['id']:22} {case['from']:7} {'FAIL' if bad else 'PASS'}    {why}")
    print(f"\n{passed} of {len(CASES)} cases pass")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
