# Larkfield support assistant — lab for module 5

> **Get this lab with its saved steps: clone it, do not download a ZIP.** A ZIP has no saved steps, and the lessons
> use them. `git clone https://github.com/AfifiNL/vibe-to-ai-engineer-lab-m05` (branch `master`), or in the Code tab of the Claude desktop app ask Claude: "Clone
> https://github.com/AfifiNL/vibe-to-ai-engineer-lab-m05 into my Documents folder, then open it." You need Python 3 and git. All six labs, and where to start:
> https://github.com/AfifiNL/vibe-to-ai-engineer-labs

An invented online lamp shop, Larkfield Lamps, has an assistant that answers customer messages from the shop's own
documents (`docs/`) and order records (`data/orders.csv`). Module 5 adds an evaluation suite: a set of customer
messages with what a good answer must contain, graders that score every answer, and a score sheet that compares each
change with the last release.

- `python3 ask.py "Do you deliver to Switzerland?"` asks one question.
- `python3 check.py` runs the checks from modules 1–4.
- `python3 eval.py` runs the eval suite (`evals/cases.json`): code checks, a model judge (`prompts/judge.md`), and the
  score sheet against `scores/release.json` with the budgets in `evals/budgets.json`.
- `python3 judge_check.py` compares the judge with our own verdicts (`evals/judge_examples.json`).
- `python3 evals/repeat.py` grades the repeat runs (saved step `repeats`): every case asked five times, live, on
  version 5 and on version 6 of the brief, so a regression can be told from noise. No model call on replay.
- `model.py` is the one door to the model; `settings.json` chooses replay (recorded real replies) or a live model;
  provider `record-missing` replays what exists and records only prompts that have no recording yet.

The git tags mark the states shown in the course: `start`, `eval-set`, `judge` (first judge, too little to read),
`judge-2` (second judge, grades form it was not asked to), `judge-fixed`, `scores`, `shorter` (the tempting change, two
regressions), `done` (back to version 5, the suite as the release rule).
After `done`: `repeats` (five live answers per case on versions 5 and 6, recorded 1 Dec 2026; `evals/repeats/`).
Then `faq-split` (the FAQ cut into one section per question: instalments passes, eval.py sees a regression in
bathroom) and `faq-held` (not released: back to the released search; repeat runs on the change, column v5-faq).

Your turn: `YOUR-TURN.md` has the module task, one task per lesson and an examiner prompt. It lives on the latest
version of the lab (branch `master`, after `faq-held`); every task runs on recorded replies.

Licence: MIT (`LICENSE`). Larkfield Lamps, its staff, customers and orders are invented.
