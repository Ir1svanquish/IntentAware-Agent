"""Derive study outcomes from local relative timestamps. No participant is auto-rejected."""
from __future__ import annotations

import math
import re
from collections import Counter


def deal(task):
    totals = [math.ceil(task["need"] / size) * price for size, price in task["deals"]]
    winner = totals.index(min(totals))
    assert totals.count(min(totals)) == 1
    return "ABCD"[winner], totals


def question(task):
    text = " ".join(f"{label}: {n} for HK$ {price}." for label, (n, price) in zip("ABCD", task["deals"]))
    return (f"For a separate order, we need {task['need']} {task['unit']}. Which offer costs the least in total? "
            "Use only one offer. Buy as many whole bundles as needed. Extras are fine.\n\n" + text)


def score(task, state, data, check):
    """Events are [milliseconds since start, event, field, value]."""
    events = data["trace"]
    if not isinstance(events, list) or not 2 <= len(events) <= 1500:
        raise ValueError("Unexpected event count")
    completed = data["done"] is True
    mode = state["mode"]
    first = {}
    picks = [None] * 8
    touched, edits, hidden, pauses = [], [], [], []
    open_now = False
    side = None
    prev = 0
    revisions = 0
    unique = {"start", "prompt", "handle", "back", "updates", "confirm", "end", "notice", "ready", "reply_form"}
    for t, kind, idx, value in events:
        if type(t) is not int or t < prev or t > 86400000 or kind not in unique | {
            "pick", "side", "hidden", "visible", "open", "close", "reread"}:
            raise ValueError("Unexpected event")
        prev = t
        if kind in unique and kind in first:
            raise ValueError("Duplicate marker")
        first.setdefault(kind, t)
        if kind == "pick":
            if type(idx) is not int or idx not in range(8) or type(value) is not int or value not in range(3):
                raise ValueError("Choice out of range")
            if "confirm" in first or ("prompt" in first and "back" not in first):
                raise ValueError("Choice outside of plan")
            allowed = range(5, 8) if "updates" in first else range(2, 5) if "back" in first else range(2)
            if idx not in allowed:
                raise ValueError("Wrong block")
            if picks[idx] is None:
                touched.append(t)
            else:
                revisions += 1
            picks[idx] = value
            if idx >= 2:
                edits.append((t, idx, value))
        elif kind == "side":
            if value not in ("A", "B", "C", "D", "unknown") or "reply_form" not in first:
                raise ValueError("Wrong reply")
            side = value
        elif kind == "open":
            if "notice" not in first or open_now:
                raise ValueError("Not yet available")
            open_now = True
        elif kind == "close":
            if not open_now:
                raise ValueError("Not yet open")
            open_now = False
        elif kind == "hidden":
            hidden.append(t)
        elif kind == "visible" and len(hidden) > len(pauses):
            pauses.append(t - hidden[-1])
    if events[0][:2] != [0, "start"] or events[-1][1] != "end":
        raise ValueError("Missing boundaries")
    if len(hidden) > len(pauses):
        pauses.append(prev - hidden[-1])
    markers = ("start", "prompt", "handle", "back", "updates", "confirm", "reply_form")
    timeline = [first.get(k) for k in markers]
    if completed and (None in timeline or None in picks or not side):
        raise ValueError("Missing responses")
    if any(b is not None and (a is None or a > b) for a, b in zip(timeline, timeline[1:])):
        raise ValueError("Impossible sequence")
    if ("notice" in first and (state["status"] != "delivered" or
        (mode == "D" and first.get("confirm", math.inf) > first["notice"]))):
        raise ValueError("Notice without delivery")
    def diff(a, b):
        return None if a is None or b is None else (b-a)/1000
    def phase(t):
        if t is None:
            return None
        return "before" if t < first.get("confirm", math.inf) else "after"
    def next_after(t):
        return next((v for v in edits if t is not None and v[0] > t), None)
    end, prompt = first["end"], first.get("prompt")
    confirm = first.get("confirm")
    at, opened = first.get("notice"), first.get("open")
    edit = edits[0][0] if edits else None
    key = task["key"]
    correct = [x == k for x, k in zip(picks, key)]
    best, totals = deal(task)
    opening_gap = diff(at, opened)
    post = next_after(opened)
    after_notice = next_after(at)
    gaps = [b[0]-a[0] for a,b in zip(edits, edits[1:])]
    flags = []
    # Flags are descriptive. No scoring or timing outcome triggers automatic deletion.
    if not completed:
        flags.append("incomplete")
    if confirm is not None and confirm < 12000:
        flags.append("short_plan")
    quick = sum(b-a < 350 for a,b in zip(touched, touched[1:]))
    if quick >= 4:
        flags.append("fast_run")
    if len(touched) == 8 and max(Counter(picks).values()) >= 7:
        flags.append("same_position")
    if opening_gap is not None and opening_gap < .15:
        flags.append("fast_open")
    if sum(pauses) >= 15000:
        flags.append("tab_away")
    if state["status"] in ("failed", "cancelled"):
        flags.append("job_" + state["status"])
    if "handle" in first and mode in "ID" and state["status"] == "delivered" and at is None:
        flags.append("notice_unobserved")
    if mode == "I" and completed and phase(at) != "before":
        flags.append("no_early_notice")
    reply = state.get("reply", "")
    match = re.match(r"^\s*[*#\s]*(?:offer\s+|option\s+)?([A-D])\b", reply, re.I)
    parsed = match[1].upper() if match else None
    if reply and not parsed:
        flags.append("check_reply")
    return dict(mode=mode, task=task["title"], finished=completed, plan_s=diff(0, confirm),
                response_s=diff(prompt, first.get("handle")), resume_s=diff(prompt, edit),
                after_action_s=diff(first.get("back"), edit), post_prompt_s=diff(prompt,confirm),
                side_s=diff(confirm,end) if completed else None, elapsed_s=end/1000,
                main_correct=sum(correct), after_correct=sum(correct[2:]), main_choices=picks,
                first_correct=(edits[0][2] == key[edits[0][1]]) if edits else None,
                side_choice=side, side_key=best, costs=totals, side_correct=(side==best) if completed else None,
                notice_phase=phase(at), opened_phase=phase(opened), open_delay_s=opening_gap,
                notice_to_edit_s=diff(at,after_notice[0]) if after_notice else None,
                second_resume_s=diff(opened,post[0]) if post and phase(opened)=="before" else None,
                first_after_open_correct=(post[2] == key[post[1]]) if post else None,
                edits_before_open=sum(t < opened for t,_,_ in edits) if opened is not None else None,
                inter_edit_s=[g/1000 for g in gaps], revisions=revisions, tab_hidden=len(hidden),
                away_s=sum(pauses)/1000, quick_gaps=quick, reread="reread" in first,
                ready_to_edit_s=diff(first.get("ready"), n[0]) if (n:=next_after(first.get("ready"))) else None,
                job=state["status"], reply=reply, ai_choice=parsed,
                ai_match=(parsed == best) if parsed else None, flags=flags, trace=events,
                effort=None, check_passed=None, check_target=check, check_choice=None, feedback_saved=False)
