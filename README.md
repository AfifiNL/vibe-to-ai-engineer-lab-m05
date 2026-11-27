# Larkfield support assistant — lab for module 4

An invented online lamp shop, Larkfield Lamps, wants an assistant that answers customer messages. This folder is that
assistant as most first versions are built: every shop document pasted into every question, and a prompt that asks the
model to sound confident.

- `python ask.py "Do you deliver to Switzerland?"` asks one question.
- `docs/` are the shop's documents, `data/orders.csv` its (invented) orders.
- `model.py` is the one door to the model; `settings.json` chooses replay (recorded real replies) or a live model.

The git tags mark the states shown in the course: `start-broken`, `lookup`, `done`.
