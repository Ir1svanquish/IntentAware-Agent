<p align="center">
  <img src="src/intentaware/ui/assets/intentaware.svg" width="56" height="56" alt="">
</p>

<h1 align="center">IntentAware Agent</h1>

<p align="center">Keep your place when a side question interrupts your work.</p>

<p align="center">
  <a href="#windows-64-bit"><strong>Download for Windows</strong></a> ·
  <a href="docs/GETTING_STARTED.md">User guide (Chinese)</a> ·
  <a href="README.md">简体中文</a>
</p>

![Current Windows workbench and floating focus indicator, shown with an example task](docs/images/workbench-focus-en.png)

IntentAware is a desktop AI assistant that helps you pick up where you left off. If a question comes up while you're writing a report, park it for later or delegate it to the assistant. Keep writing, then read the answer when you finish the section.

## Features

- **Pick up where you left off.** The workbench keeps your main task, confirmed progress, next action, and parked questions together. Those records are available after a restart.
- **See your focus status at a glance.** The draggable Windows indicator stays on top. Green means progress, amber means preparation, and red means a possible detour. Use automatic recognition, manual capture, and configurable idle reminders.
- **Delegate to the AI assistant.** Submit a side question from the floating indicator for background processing. Show the answer when it is ready or hold it until you click **Reach checkpoint**.

## AI assistant and model setup

Screen recognition uses your goal and next step to judge how the visible activity relates to your task. For delegation, the assistant works from the question you submit and can search public sources. Your confirmed progress and parked questions stay available when you reopen the workbench.

- **Share one model.** Delegation uses Codex by default. Choose a model under **Settings → Codex model → Load models**. An image-capable model can also handle screen recognition after you allow screenshot sharing.
- **Configure them separately.** Use **Settings → Full-display recognition → Configure a compatible vision service** for an OpenAI-compatible vision model. Launch with `--delegator live` to use a separate delegation model and search provider. [Setup guide (Chinese)](docs/GETTING_STARTED.md#接入分类器或委托执行器)

## Quick start

### Windows 64-bit

1. Sign in to GitHub, open the [Windows builds](https://github.com/Ir1svanquish/IntentAware-Agent/actions/workflows/windows-exe.yml?query=branch%3Amain), and select the latest successful run.
2. Download **IntentAware-Windows-x64.zip** from **Artifacts** at the bottom of the run page and extract the entire ZIP.
3. Open the `IntentAware` folder and double-click `IntentAware.exe`. The portable build includes its runtime.

Enter your main task and next step, then click **Start focus**. [Focus mode guide (Chinese)](docs/GETTING_STARTED.md#windows-专注悬浮窗试用)

### Run from source

You need Python 3.11 or newer. Run these commands in PowerShell from the repository root.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m intentaware --vision-preview --lang en
```

See the [user guide (Chinese)](docs/GETTING_STARTED.md#手动模式与平台限制) for launch options and recognition support on other platforms.

## Data and privacy

Tasks, progress, and parked questions are stored locally in SQLite. A clear match using the foreground window title can be checked on the device. A visual model request sends a screenshot of the selected display, the current goal, and the next step. The screenshot includes visible windows on that display. You can revoke Codex screenshot permission in Settings. For a Codex delegation, the app sends only the question you enter.

## Documentation

[User guide (Chinese)](docs/GETTING_STARTED.md) · [Offline demo](docs/MVP_DEMO.en.md) · [Research and evaluation](experiments/README.en.md) · [Developer docs](docs/README.en.md)
