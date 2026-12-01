# Your turn — module 5

Everything here runs on recorded answers and recorded verdicts: no key, no bill. Open this folder in the Claude app's
Code tab and type the prompts as written. "Saved steps" are git tags: `start`, `eval-set`, `judge`, `judge-2`,
`judge-fixed`, `scores`, `shorter`, `done`, `repeats`, `faq-split`, `faq-held` and
`faq-corrected`. Ask Claude to go to one
("Check out the tag shorter").
This page lives in the latest version of the lab (`master`): after a visit to a saved step, ask "Check out master"
to see it again. New to code folders? The module 1 lab has a page for you, `START-HERE.md`.

One thing to know first: the bot's answers are recorded, so `ask.py` works only for the course's own questions (they
are in `questions.json` and `evals/cases.json`). A new question stops with "no recorded reply". `eval.py` and
`python3 evals/repeat.py` work on recordings only, with no model call.

## The module task

**In the lab.** Go to the saved step `shorter` (version 6 of the brief: "Answer in one short sentence.") and run the
suite:

    Check out the tag shorter, run python3 eval.py, and show the output exactly as printed. Do not edit any file.

The REGRESSION line names two cases. Read the two answers behind them:

    Run python3 ask.py "I want to send back my whole order, it was delivered 10 days ago. Do I get the delivery cost back as well?", then python3 ask.py "Where is my order LL20425? It hasn't arrived yet." Show both outputs exactly as printed. Do not edit any file.

Would you send them to a customer? Then go to the saved step `repeats`, where every case was asked five times on
version 5 and five times on version 6, with nothing else changed:

    Check out the tag repeats, run python3 evals/repeat.py, and show the output exactly as printed. Do not edit any file.

Count how often the two cases passed on version 6. Then find the cases that pass less often on version 6 than on
version 5, and ask to see why: is the bot worse there, or is the grader too strict?

**On your own app.** Write your first ten cases: a real customer message each, with one line that says what a good
answer must contain, in words a stranger could check. Take at least three from things that already went wrong.

## More, lesson by lesson

1. *Lesson 1.* At `eval-set`, ask: "Show me the bathroom case in evals/cases.json. Which phrases does its code check
   accept?" Then write one answer that a customer would find right and that the phrase check would still fail.
2. *Lesson 2.* At `judge`, run `python3 eval.py` and pick one case where the code checks and the judge disagree
   (where-order, for example). Find the detail the judge calls invented in `docs/` or in the order records. Then at
   `judge-fixed`, run `python3 judge_check.py`: which three rows does the code get wrong, and why?
3. *Lesson 3.* At `scores`, ask: "Show me evals/budgets.json and the score sheet of python3 eval.py." Which budget
   has the least room? Then run `git diff scores shorter -- prompts/support.md` and `python3 check.py` at `shorter`.
   What would you have decided with the old checks only?
4. *Lesson 4.* At `faq-split`, run `python3 eval.py`: which case breaks? At `faq-held`, run
   `python3 evals/repeat.py` and compare the columns for instalments, bathroom and custom-return. Then check out
   `faq-corrected` and read the newest entry of `prompts/CHANGELOG.md`. Was holding the change right? What would a
   release rule that reads five runs look like?

## The examiner

Paste this into the Chat tab of the Claude app. It asks, you answer, it marks.

    You are examining me on module 5 of a course on making AI prototypes production-ready. Ask me five questions,
    one at a time, and wait for my answer each time. Cover: what an eval and a test set are, and why each case needs
    a written rule; when to use a code check and when a model judge with a rubric, and how to check the judge itself;
    what a regression is, and why a cheaper or faster change can still be refused; why cost and latency budgets
    belong on the score sheet; why one recorded reply per case cannot tell a real break from noise, and what running
    each case several times can and cannot show. After each answer, say in two sentences what was right and what
    was missing. Do not give the full answer until I have tried. At the end, give me a mark out of five and the one
    idea I should review. Use plain words.
