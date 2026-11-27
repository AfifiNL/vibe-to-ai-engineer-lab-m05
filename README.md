# Larkfield support assistant — lab for module 5

An invented online lamp shop, Larkfield Lamps, has an assistant that answers customer messages from the shop's own
documents (`docs/`) and order records (`data/orders.csv`). Module 5 adds an evaluation suite: a set of customer
messages with what a good answer must contain, graders that score every answer, and a score sheet that compares each
change with the last release.

- `python3 ask.py "Do you deliver to Switzerland?"` asks one question.
- `python3 check.py` runs the checks from modules 1–4.
- `model.py` is the one door to the model; `settings.json` chooses replay (recorded real replies) or a live model.

The git tags mark the states shown in the course: `start`, `eval-set`, `judge`, `scores`, `shorter`, `done`.
