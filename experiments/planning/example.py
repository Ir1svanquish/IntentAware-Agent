"""One synthetic planning round for checking the v4 scoring conventions."""

import json
from pathlib import Path

from .metrics import score


def example():
    ferry = json.loads(Path(__file__).with_name("tasks.json").read_text(encoding="utf-8"))["plans"][0]
    markers = [
        (0, "start"), (3000, "prompt"), (4500, "handle"), (4700, "back"),
        (8000, "ready"), (13000, "updates"), (23000, "confirm"),
        (23200, "reply_form"), (23201, "notice"), (23800, "open"), (29000, "end"),
    ]
    trace = [[ms, name, None, None] for ms, name in markers]
    choices = [0, 1, 1, 0, 2, 1, 2, 0]
    times = [1000, 2000, 7000, 9000, 12000, 15000, 18000, 22000]
    trace.extend([t, "pick", i, choices[i]] for i, t in enumerate(times))
    trace.append([28000, "side", None, "C"])
    state = {"mode": "D", "status": "delivered", "reply": "C. Two bundles cost HK$238."}
    result = score(ferry, state, {"trace": sorted(trace), "done": True}, None)
    return {k: result[k] for k in (
        "resume_s", "post_prompt_s", "side_s", "elapsed_s", "after_correct", "side_key", "costs",
    )}


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
