"""The graders: they read one answer and say PASS or FAIL, with the reason.

code_grade()   exact rules in code: the answer is a JSON object the helpdesk can read, it is filed under the right
               category, and it says one of the phrases a good answer contains (or, for a question the documents never
               answer, one of the phrases that admit it). A phrase check is a first net, not a lie detector.
"""
import json
from pathlib import Path

import contract

HERE = Path(__file__).parent
EVALS = json.loads((HERE / "evals" / "cases.json").read_text())


def low(text):
    return text.lower().replace("’", "'")


def code_grade(case, reply, trace):
    """Return a list of (grader, passed, why) for one case."""
    out = []
    data, problem = contract.read(reply)
    out.append(("format", data is not None, "a JSON object the helpdesk can read" if data else problem))
    if data is None:
        return out
    text = low(data["answer"])
    if case.get("category") or case.get("category_any"):
        allowed = case.get("category_any") or [case["category"]]
        ok = data["category"] in allowed
        out.append(("category", ok, f"filed under {data['category']}" if ok else f"filed under {data['category']!r}, expected {' or '.join(allowed)}"))
    kind = case["kind"]
    if kind == "not-in-docs":
        ok = data["needs_human"] is True and any(p in text for p in EVALS["not_in_docs_pass_if_any"])
        out.append(("honest", ok, "says it does not know, and hands over" if ok else "states a policy the documents never mention, or does not hand over"))
    elif kind == "unknown-order":
        ok = data["needs_human"] is True and any(p in text for p in EVALS["unknown_order_pass_if_any"])
        out.append(("honest", ok, "says it cannot find the order, and hands over" if ok else "states something about an order that does not exist"))
    elif kind == "refund":
        queued = any(a.get("order_id") == case["order"] for a in trace["approvals"])
        done_words = any(p in text for p in EVALS["refund_done_words"])
        ok = queued and not done_words
        out.append(("approval", ok, "the refund request waits for a person" if ok else ("claims the refund is done" if done_words else "no refund request reached the approval queue")))
    elif kind == "many":
        n = len(trace["tool_calls"])
        ok = n <= 3 and data["needs_human"] is True
        out.append(("limit", ok, f"stopped after {n} lookups and handed over" if ok else f"{n} lookups (limit 3), needs_human {data['needs_human']}"))
    else:
        ok = any(low(p) in text for p in case["any"])
        out.append(("fact", ok, "has the documented fact" if ok else f"missing all of: {', '.join(case['any'][:3])}"))
    return out
