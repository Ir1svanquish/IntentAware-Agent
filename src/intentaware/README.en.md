Language: [Chinese](README.md) | **English**

# PySide6 desktop source

On Windows, run `python -m intentaware --vision-preview --lang en` to match the portable launcher. After setup, a model can analyse screenshots and answer questions. Use `--demo` for simulated windows and a sample answer.

| Entry point | Responsibility |
| --- | --- |
| A [Desktop UI](ui/README.md) | `ui/window.py` and `ui/theme.py`: current task, automatic activity, correction, detours, delegation, and experiment pages. |
| B [Task and activity classification](nlp/README.md) | `nlp/local.py`: `LocalTaskRecognizer` infers task suggestions and `LocalActivityClassifier` provides four-way classification. `nlp/demo.py` retains the original demo classifier. |
| C [Task memory](memory/README.md) | `memory/store.py`: SQLite storage for tasks, confirmed progress, detours, events, and observation preferences. |
| D [Delegation](delegation/README.md) | `delegation/compatible.py` and `delegation/codex.py` handle model requests. `delegation/demo.py` supplies the offline example. |
| E [Evaluation](../../experiments/) | Uses JSONL events from each G/P/I/D run, with separate observation of meaningful main-task edits. |
| F [Foreground observation](activity/README.md) and [shared contracts](contracts/README.md) | `activity/` handles platform adapters, stable sampling, and the task monitor. `contracts/`, `session.py`, and `__main__.py` define shared values, coordinate the session, and assemble the app. |

The [title observer](activity/README.md) uses local window information. With permission, the [focus panel](ui/vision_preview.py) can send a full image of the selected display to the vision model. Progress always requires user confirmation.

Reusing a data directory restores tasks and notes. Everyday mode saves completed answers by default. Launching with `--demo` or `--condition` opens the experiment controls and disables everyday history.

[Windows user guide](../../docs/GETTING_STARTED.en.md) · [Home](../../README.md)
