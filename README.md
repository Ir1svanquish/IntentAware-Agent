<p align="center">
  <img src="src/intentaware/ui/assets/intentaware.svg" width="64" height="64" alt="">
</p>

<h1 align="center">IntentAware Agent</h1>

<p align="center"><strong>Keep reading while your AI assistant looks up a side question.</strong><br>
A Windows focus companion that remembers where you stopped and what to do next.</p>

<p align="center">
  <a href="#windows-64-bit"><strong>Download for Windows</strong></a> ·
  <a href="#a-reading-session">See how it works</a> ·
  <a href="docs/GETTING_STARTED.en.md">User guide</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://github.com/Ir1svanquish/IntentAware-Agent/actions/workflows/windows-exe.yml?query=branch%3Amain"><img src="https://github.com/Ir1svanquish/IntentAware-Agent/actions/workflows/windows-exe.yml/badge.svg?branch=main" alt="Windows portable build status"></a>
</p>

![The workbench shows the paper, the next section to read, the last confirmed progress and the evidence for the current focus assessment.](docs/images/workbench-focus-en.png)

You're halfway through an equation when you wonder why the authors chose that scaling factor. Opening another tab might cost you the thread of the argument. IntentAware lets you save the question or ask an AI assistant in the background. Finish the section, check the answer and return to the line you marked.

## Windows 64-bit

1. Sign in to GitHub and open the [Windows builds for main](https://github.com/Ir1svanquish/IntentAware-Agent/actions/workflows/windows-exe.yml?query=branch%3Amain). Select the latest successful run.
2. Under **Artifacts**, download **IntentAware-Windows-x64.zip** and extract the entire archive.
3. Open the `IntentAware` folder and double-click **IntentAware.exe**. Keep the `_internal` folder beside it. Python is included.

**Try it without a model.** Save a task, a next step and a detour locally, or run the [offline walkthrough](docs/MVP_DEMO.en.md) with sample answers. For live answers and screen analysis, [connect a model](#connect-a-model).

## A reading session

### 1. Mark your place

In **Workbench → Edit task**, enter a goal and a concrete next step. Use **Confirmed progress** as a bookmark. For the paper above, “Page 4, Figure 2. Marked Q, K and V. Paused at Equation (1).” is enough to pick up the argument tomorrow.

Click **Start focus**. The workbench minimizes and a small, draggable signal stays above your other windows.

<p align="center">
  <img src="docs/images/signal-ready.png" width="31%" alt="Green, on task. A badge shows one answer waiting.">
  <img src="docs/images/signal-preparing.png" width="31%" alt="Amber, preparing.">
  <img src="docs/images/signal-detour.png" width="31%" alt="Red, possible detour.">
</p>

**Green** means the activity appears to advance your goal. **Amber** means it may be useful preparation, such as reading a definition. **Red** flags a possible detour or prolonged inactivity. Click the light to inspect the evidence, the pencil to edit your task or the speech bubble to ask a question.

### 2. Ask without switching tabs

Type **“Why scale attention scores by √dₖ?”** in the floating panel. Choose **Model search** if your provider supports it, then **Submit request**. Press `Esc` to collapse the panel and keep reading. A number on the speech bubble tells you an answer is waiting.

<p align="center">
  <img src="docs/images/checkpoint.png" width="49%" alt="The request is ready. Its answer is hidden until the reader chooses Reach checkpoint or View early.">
  <img src="docs/images/desktop-delegation.png" width="49%" alt="The expanded answer includes a source link to the original paper.">
</p>

**You decide when to stop.** At the end of the section, select **Reach checkpoint** to reveal completed answers. Choose **View early** if you're stuck. **Expand** opens the answer and any source links, so you can [check the original paper](https://arxiv.org/pdf/1706.03762#page=4).

### 3. Return to the task

For a question you'd rather handle yourself, use **Detours & Recovery → New detour**. Save a note, a link and why it matters. **Back to workbench** takes you to your last confirmed progress and next step.

<details>
<summary><strong>See a saved detour and the return prompt</strong></summary>

<p align="center"><img src="docs/images/detour.png" width="660" alt="A saved comparison of two figures and a prompt to return to Equation (1)."></p>
</details>

<details>
<summary><strong>Find an answer after restarting</strong></summary>

Open <strong>Delegation → History</strong> to search delivered answers by task, question, text or model. With history enabled, completed requests waiting at a checkpoint stay hidden until you choose to read them.

<p align="center"><img src="docs/images/history.png" width="800" alt="A search for attention retrieves the earlier answer with its original citation."></p>
</details>

## Connect a model

Open **Settings → AI models → Configure vision model**. Enter an OpenAI-compatible Chat Completions endpoint and any required API key. Select **Load models**, choose a model with image input, check **Also use for delegation** and select **Apply**. Review the destination before allowing screenshots.

<p align="center"><img src="docs/images/model-setup.png" width="540" alt="An example local model service with image input and the option to share the model with delegation."></p>

The screenshots use an example task, model ID and answer. Your provider determines which models and tools are available. You can also use separate models or a text-only model for delegation.

| Answer mode | When to use it |
| --- | --- |
| **Direct answer** | Ask the model a question without an additional search by the app. |
| **Model search** | Ask a supported provider to search and return citations. |
| **Web search** | Let IntentAware retrieve public pages and check quoted excerpts against them. |

[Model setup, shortcuts and troubleshooting](docs/GETTING_STARTED.en.md)

## What the AI sees

- **Focus recognition** first checks the active window title locally. When visual analysis is needed and enabled, the selected service receives a screenshot of the **entire selected display**, your goal and your next step. An app allowlist controls when capture is permitted. Other visible windows can still appear in the image.
- **Delegation** uses the question you submit. Your progress notes and previous answers are not automatically added. Web search can send your question to external search services.
- **Task memory** lives in a local SQLite database. You control confirmed progress. In everyday mode, completed requests, answers and sources are stored in plain text by default. Disable future saves under **Settings → Delegation history** or delete individual entries in **History**.

## Run from source

On Windows with Python 3.11 or later, double-click `start.bat` or run these commands in PowerShell from the repository root.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m intentaware --vision-preview --lang en
```

[Developer guide](docs/README.en.md) · [Tests](tests/README.en.md) · [Evaluation](experiments/README.en.md) · [Report an issue](https://github.com/Ir1svanquish/IntentAware-Agent/issues)
