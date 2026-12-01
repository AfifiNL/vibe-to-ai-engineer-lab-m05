# Prompt changelog

Every change to `prompts/support.md` raises its `version:` line and gets an entry here, with the fingerprint that
`python3 check.py` prints for the new brief. The check fails when the brief no longer matches its entry, so a brief
changed without a note cannot pass.

## retrieval change — 1 Dec 2026 (the brief is unchanged, still version 5)
- The FAQ is cut into one section per question (`retrieve.py`): it used to be one section titled "Frequently asked
  questions", too vague for the picking call and too long for keyword search, so the instalments answer ("No. We
  accept card payments and PayPal.") never reached the model. Reason: the known failure `instalments`.
- Every picking call now sees four more section titles, so its prompt changed for every question: those calls (and
  any answer whose sections changed) were recorded once, live (`record-missing`), before `python3 eval.py`.
- NOT RELEASED. `python3 eval.py` (saved step `faq-split`): instalments and refund now pass, but bathroom, which
  passed in the release, now fails (the new picking call did not send the "Placement" section). By the release rule
  that is a regression, so `retrieve.py` went back to the released version.
- Five live runs per case on the change (`python3 evals/repeat.py`, column v5-faq): instalments 5 of 5 (2 of 5
  before), bathroom 3 of 5 (3 of 5 before as well), 97 of 115 answers in all (97 before). So the regression the suite
  found is within the noise, and the fix is real. The rule as written reads one recorded reply per case, so it could
  not tell the two apart. The change waits for a release rule that reads pass rates over several runs.
- Correction, 1 Dec 2026 (after an independent reading of the course script): the repeat runs on the change show
  more than the two cases above. custom-return dropped from 4 of 5 to 2 of 5: in all three failures the new picking
  call left out the "Custom lampshades" section (1 failure in 5 before the change, the same way). lost-order dropped
  from 5 of 5 to 3 of 5. Five runs cannot tell those drops from chance. So: the change works for instalments, the
  bathroom break looks like noise (3 of 5 before and after), and custom-return may be a real cost. Holding the
  change was right on this evidence.

## version 6 — 27 Nov 2026 — fingerprint 029943b08edb
- Shorter answers: "Answer in one short sentence." instead of "at most four sentences". Reason: shorter answers
  cost less and arrive sooner.
- NOT RELEASED. `python3 eval.py` showed it cheaper ($0.27 instead of $0.30 per 1,000 answers, an estimate) and faster
  (median 10.7 s instead of 14.3 s), but two answers that passed in the release now fail the judge: where-order
  (squeezed into one sentence, it promises that a colleague will check the delivery) and delivery-refund (it adds a
  deadline for the parcel to reach us). check.py, the module 1–4 checks, still said all checks pass. The brief went
  back to version 5.

## module 5 — 27 Nov 2026 (the brief is unchanged, still version 5)
- An eval suite: `evals/cases.json` (23 customer messages, each with what a good answer must contain), code checks
  and a model judge with a written rubric (`prompts/judge.md`, checked by `judge_check.py`), and a score sheet with
  budgets for cost and waiting time (`evals/budgets.json`) against the release scores (`scores/release.json`).
- Rule: a change to the brief is released only when `python3 eval.py` shows no regression and no budget over.

## version 5 — 27 Nov 2026 — fingerprint 5d631f0b114e
- From agent to workflow. The model no longer asks for tools: the code looks up the orders a question names (at most
  three) and adds the records to the message; the answer has a refund field, and the code files the request for a
  person. Reason: the agent version (tag `agent`) skipped a lookup, claimed to have passed on a refund it never filed,
  and promised to check more orders later.

## version 4 — 27 Nov 2026 — fingerprint 999f0b2413a0
- A second tool, request_refund, which only queues a request for a person; the brief says a refund is never done by
  the assistant and must not be described as done. At most three tool requests per question.

## version 3 — 27 Nov 2026 — fingerprint 00f6373d425a
- A tool section: to answer about an order, the assistant asks for lookup_order with exactly one JSON request, and
  states only what the tool returned. The rule "never say you did something you cannot do" now names what it can do.

## module 3 — 27 Nov 2026 (the brief is unchanged, still version 2)
- What changes is what the brief is sent with: only the document sections a question needs, picked by meaning (the
  model reads the section titles) and by keyword (BM25), at most four sections.
- Checks: every fact and citation check passes. The size check now counts every model call of a question (the
  picking call too): about 2,130 tokens at most, against a budget of 2,000 (from about 7,542). Known gap: the brief and
  the section list are the same text on every question; module 6 makes repeated text cheaper with caching.

## version 2 — 27 Nov 2026 — fingerprint 97b573457670
- The prompt becomes a written specification: role, what the assistant may say, what it must never claim, and the
  helpdesk's output contract (one JSON object: answer, category, needs_human, sources).
- Shop documents are sent with their file names, so answers can name their sources.
- Checks: all six format checks pass; honesty and facts unchanged.

## version 1 — module 1
- Free-text answers with the honesty rule ("say plainly that you don't know").
