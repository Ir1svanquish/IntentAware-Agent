<p align="center">
  <img src="src/intentaware/ui/assets/intentaware.svg" width="64" height="64" alt="">
</p>

<h1 align="center">IntentAware Agent</h1>

<p align="center"><strong>Ask a question without losing your place.</strong><br>
Keep working while your AI assistant looks things up. Read the answers when you're ready.</p>

<p align="center">
  <a href="https://github.com/Ir1svanquish/IntentAware-Agent/releases/latest/download/IntentAware-Windows-x64.zip"><strong>Download for Windows x64</strong></a> ·
  <a href="#a-reading-session">See how it works</a> ·
  <a href="docs/GETTING_STARTED.en.md">User guide</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://github.com/Ir1svanquish/IntentAware-Agent/actions/workflows/windows-exe.yml?query=branch%3Amain"><img src="https://github.com/Ir1svanquish/IntentAware-Agent/actions/workflows/windows-exe.yml/badge.svg?branch=main" alt="Windows portable build status"></a>
</p>

![The workbench shows where you paused in the paper, what to read next and why the current page matches your task.](docs/images/workbench-focus-en.png)

You're reading *Attention Is All You Need* when a detail in Equation (1) catches your eye. Why divide by √dₖ?

IntentAware is a Windows app that lets you ask that question without leaving the paper. Send it from the floating panel and finish the paragraph. A small badge tells you when the answer is ready. If you'd rather work it out yourself, save the question with your reading notes.

## Windows 64-bit

1. [Download the portable ZIP](https://github.com/Ir1svanquish/IntentAware-Agent/releases/latest/download/IntentAware-Windows-x64.zip). Python is included.
2. Right-click the ZIP and choose **Extract All**.
3. Open the `IntentAware` folder and double-click **IntentAware.exe**. Keep the `_internal` folder beside the executable.

[Release notes](https://github.com/Ir1svanquish/IntentAware-Agent/releases/latest) · [SHA-256 checksum](https://github.com/Ir1svanquish/IntentAware-Agent/releases/latest/download/IntentAware-Windows-x64.zip.sha256)

You can start saving tasks and notes right away. Try the [offline demo](docs/MVP_DEMO.en.md) for a sample answer, or [connect a model](#connect-a-model) to ask your own questions and analyze what's on screen.

## A reading session

### 1. Mark your place

Open **Workbench → Edit task**. Write down what you're working on and what you'll do next. Use **Confirmed progress** to leave yourself a note for tomorrow.

> Page 4, Figure 2. Marked Q, K and V. Paused at Equation (1).

Click **Start focus**. The workbench minimizes, leaving a small light above your other windows. Drag it anywhere on screen.

<p align="center">
  <img src="docs/images/signal-ready.png" width="31%" alt="Green, on task. A badge shows one answer waiting.">
  <img src="docs/images/signal-preparing.png" width="31%" alt="Amber, preparing.">
  <img src="docs/images/signal-detour.png" width="31%" alt="Red, possible detour.">
</p>

The light turns **green** when your work matches your goal and **amber** when you're doing something related, like looking up a definition. **Red** suggests you may have gone off track or been inactive for a while.

Click the light to see why it changed. Use the pencil to edit your task.

### 2. Ask without switching tabs

Click the speech bubble and ask **“Why scale attention scores by √dₖ?”** To get sources, choose **Model search** if your provider supports it. Click **Submit request**, then press `Esc` to get back to the paper.

<p align="center">
  <img src="docs/images/checkpoint.png" width="49%" alt="An answer is ready. Reach checkpoint and View early let you choose when to see it.">
  <img src="docs/images/desktop-delegation.png" width="49%" alt="The expanded answer includes a source link to the original paper.">
</p>

**You choose the checkpoint.** When you finish the section, click **Reach checkpoint** to see all the answers that are ready. If you're stuck, choose **View early** to read just one. Click **Expand** to read the full answer and [check the cited passage in the paper](https://arxiv.org/pdf/1706.03762#page=4).

### 3. Pick up where you left off

Want to compare Figure 2 with the encoder diagram later? Open **Detours & Recovery → New detour** and save the link with a short note. Click **Back to workbench** to see where you paused and what you planned to do next.

<details>
<summary><strong>See the saved note alongside the original task</strong></summary>

<p align="center"><img src="docs/images/detour.png" width="660" alt="A saved comparison of two figures and a prompt to return to Equation (1)."></p>
</details>

<details>
<summary><strong>Find an answer after restarting</strong></summary>

Search past answers by task, question, answer text or model in <strong>Delegation → History</strong>. If you closed the app before reaching a checkpoint, you'll find any pending answers in <strong>Delegation</strong>.

<p align="center"><img src="docs/images/history.png" width="800" alt="A search for attention retrieves the earlier answer with its original citation."></p>
</details>

## Connect a model

You can use one model for screen recognition and questions, or choose a different model for each. If you only want to ask questions, a text model is enough.

To use one model for both, open **Settings → AI models → Configure vision model**.

1. Enter the base URL for your provider's OpenAI-compatible Chat Completions API and an API key if required.
2. Click **Load models** and pick a model that accepts images.
3. Check **Also use for delegation**, then click **Apply**. Confirm where your screenshots will go before you allow sharing.

<p align="center"><img src="docs/images/model-setup.png" width="540" alt="An example local model service with image input and the option to share the model with delegation."></p>

The screenshots show a sample task, model ID and answer. Available tools vary by provider.

| Answer mode | What happens when you ask a question |
| --- | --- |
| **Direct answer** | The model answers your question. IntentAware skips the web search. |
| **Model search** | Your provider uses its built-in search tool to find and cite sources. |
| **Web search** | IntentAware finds public pages and checks that each quoted passage appears in its source. |

[Model setup, shortcuts and troubleshooting](docs/GETTING_STARTED.en.md)

## What the AI sees

- **When you start focus**, IntentAware first checks the active window title on your computer. If you've enabled visual analysis and the title isn't enough, the model receives your goal, your next step and a screenshot of the **entire selected display**. The allowlist controls when screenshots are taken. Other visible windows can still appear in them.
- **When you ask a question**, the assistant gets what you type. IntentAware leaves out your progress notes and past answers unless you include them yourself. **Web search** may also send your question to external search services.
- **Local storage.** IntentAware saves tasks and notes on your computer in SQLite. By default, it also saves questions, answers and sources in plain text. Turn off future saves in **Settings → Delegation history** or delete individual entries in **History**.

## Evaluation

GPT and DeepSeek each classified 58 of 60 short activity descriptions correctly. Keyword rules classified 19. The test used text descriptions. Accuracy on full-screen images remains an open question.

In 16 planning sessions, users confirmed their plans sooner when answers waited for a checkpoint. They then spent longer on the side question. We found no clear reduction in total time.

[Recalculate the scores and read the study limitations](experiments/README.en.md)

## Run from source

On Windows with Python 3.11 or later, double-click `start.bat` or run these commands in PowerShell from the repository root.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m intentaware --vision-preview --lang en
```

[Developer guide](docs/README.en.md) · [Tests](tests/README.en.md) · [Evaluation](experiments/README.en.md) · [Report an issue](https://github.com/Ir1svanquish/IntentAware-Agent/issues)

## License

IntentAware is available under the [MIT License](LICENSE). The Windows package includes [third-party notices](scripts/windows-portable/THIRD-PARTY.md).
