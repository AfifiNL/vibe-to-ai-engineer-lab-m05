"""The one door to the language model. Every part of the assistant asks the model through ask().

Which model answers is set in settings.json:
  "replay"      answers from recordings/: real replies recorded earlier, so the same question gives the same answer
                every time (this is what the checks use; a live model can answer differently on every run)
  "anthropic"   the Anthropic API through the official Python package (needs ANTHROPIC_API_KEY in a .env file
                that never appears on screen)
  "claude-cli"  the Claude command line tool signed in on this computer (how the course recorded its replies)
Set "record": true to save every live reply into recordings/ for later replay.
"""
import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).parent
SETTINGS = json.loads((HERE / "settings.json").read_text())
RECORDINGS = HERE / "recordings"


class NoRecording(Exception):
    pass


def key(system, messages, model):
    blob = json.dumps({"model": model, "system": system, "messages": messages}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode()).hexdigest()[:20]


def ask(system, messages, provider=None):
    """Send a system prompt and messages; return the reply text."""
    provider = provider or SETTINGS["provider"]
    model = SETTINGS["model"]
    k = key(system, messages, model)
    if provider == "replay":
        f = RECORDINGS / f"{k}.json"
        if not f.exists():
            raise NoRecording(f"no recorded reply for this exact prompt ({k}); record it with a live provider first")
        return json.loads(f.read_text())["reply"]
    started = time.time()
    if provider == "anthropic":
        import anthropic                                            # pip install anthropic
        client = anthropic.Anthropic()                              # reads ANTHROPIC_API_KEY
        r = client.messages.create(model=model, max_tokens=SETTINGS["max_tokens"], system=system, messages=messages)
        reply = r.content[0].text
    elif provider == "claude-cli":
        prompt = "\n\n".join(m["content"] for m in messages if m["role"] == "user")
        with tempfile.TemporaryDirectory() as empty:                # an empty folder: no project files reach the model
            out = subprocess.run(["claude", "-p", "--no-session-persistence", "--model", model, "--system-prompt", system,
                                  "--tools", "", "--output-format", "json", prompt],
                                 cwd=empty, capture_output=True, text=True, timeout=300)
        data = json.loads(out.stdout)
        if data.get("is_error"):
            raise RuntimeError(data.get("result"))
        reply = data["result"]
    else:
        raise ValueError(f"unknown provider {provider!r}")
    if SETTINGS.get("record"):
        RECORDINGS.mkdir(exist_ok=True)
        (RECORDINGS / f"{k}.json").write_text(json.dumps({
            "provider": provider, "model": model, "recorded": time.strftime("%Y-%m-%d %H:%M"),
            "seconds": round(time.time() - started, 1), "question": messages[-1]["content"][-300:], "reply": reply}, indent=1, ensure_ascii=False))
    return reply
