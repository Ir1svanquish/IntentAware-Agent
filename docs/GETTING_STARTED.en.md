[Home](../README.md) · **English** · [简体中文](GETTING_STARTED.md)

# Getting started with IntentAware on Windows

[Download the portable app](../README.md#windows-64-bit) or [run it from source](../README.md#run-from-source). IntentAware opens in English the first time you use it. To switch languages, go to **Settings → Interface language** and restart the app. You can switch between light and dark themes in **Settings → Appearance** at any time.

## Your first task

Open **Workbench → Edit task**. Suppose you're debugging a CSV importer. What would you want to remember when you come back tomorrow?

| Field | Example |
| --- | --- |
| Main task | Fix the CSV importer |
| Next step | Add a test for a quoted comma in `main.py`. |
| Confirmed progress | Traced the problem to line 14, where “Smith, Jane” gets split in two. |

Click **Save changes**, then **Start focus**. The workbench minimizes and a small light appears above your other windows. Drag the light or its label to move it. Click the pencil to update your task.

You can save tasks, progress notes and ideas without a model. The [offline demo](MVP_DEMO.en.md) lets you try asking a question and reading the answer later.

## Choose a model

Open **Settings → AI models**. Pick the setup that fits how you work.

| I want to… | Where to start |
| --- | --- |
| Ask questions only | Under **Delegation model**, click **Set up model**. Leave **Also use for screen recognition** unchecked. |
| Use the same model for questions and screen recognition | Click **Configure vision model**. Choose a model that accepts images and check **Also use for delegation**. |
| Use two different models | Set up each model separately and leave both sharing options unchecked. |

1. Enter the base URL for your provider's OpenAI-compatible Chat Completions API, including the version path if there is one. Use HTTPS for remote services. A server on your own computer can use HTTP on `localhost`.
2. Enter an API key if your provider requires one. Click **Load models** and type part of a name to narrow the list. If your provider doesn't publish a list, enter the model ID directly.
3. Click **Apply**. Before allowing screen recognition, check which service will receive your screenshots.

<p align="center"><img src="images/model-setup.png" width="540" alt="A local service with one model selected for both screen recognition and questions. The model ID is an example."></p>

If you already use the Codex CLI, you can also load the models available to your signed-in account from the Codex settings.

## Recognition and alerts

In **Automatic** mode, IntentAware first checks the active window title on your computer. A project name or paper title may be enough to recognize what you're doing. If the title is vague and you've enabled visual analysis, the model uses a screenshot, your goal and your next step.

**Choose what to share.** Click the light to open **Focus details** and choose a display. Screenshots include **everything visible on that display**. Close or move sensitive windows before you start.

- **Limit when screenshots are taken.** In **Settings → Capture allowlist**, enter one program name per line, such as `Code.exe`. If the list has entries, both automatic and manual capture require one of those programs to be the active window. Leave it blank to use only the built-in exclusions.
- **Pause capture.** While the workbench or focus panel is open, automatic capture pauses. Click **Pause recognition** if you want it to stay paused after you close the panel.
- **Take a screenshot yourself.** In **Manual** mode, click **Capture in 2 seconds** or press `Ctrl+Alt+F8`. Change the shortcut in **Settings → Full-display recognition**. If you've set up a vision model, each manual capture asks it for a fresh assessment.

Reading a long passage can look like inactivity. If the red light comes on while you're reading, open **Settings → Focus alerts** to give yourself more time or turn off the sound.

<details>
<summary><strong>How often does IntentAware send a screenshot?</strong></summary>

IntentAware waits at least eight seconds between automatic requests. If you scroll or turn a page in the same window, it waits for the screen to stay still for two seconds. It sends these updates at most once every 15 seconds. Automatic screenshots are at most 1,280 pixels wide or tall.

If you switch away and return to the same view, IntentAware can reuse a recent result. It keeps up to six results in memory for 90 seconds each. Pausing recognition or changing the task, model or allowlist clears them.

</details>

## Ask a question and choose when to read the answer

Click the speech bubble and type your question. Include any details the assistant needs. IntentAware doesn't attach screenshots, progress notes or earlier answers to your question.

For example, try “How can I read a CSV row in Python without splitting a quoted name like ‘Smith, Jane’?” If you're using a custom API, choose how the assistant should answer.

| Mode | How it works |
| --- | --- |
| **Direct answer** | Sends your question to the model. IntentAware skips the web search. |
| **Model search** | Uses your provider's search tool to find and cite sources. This may cost extra. |
| **Web search** | IntentAware may send the question to DuckDuckGo or Wikipedia. It passes excerpts from up to two public pages to the model. For some Python modules, it can go straight to the official documentation. |

Click **Submit request** and press `Esc` to keep working. After a **Web search** request, the selector returns to **Direct answer**.

<p align="center"><img src="images/signal-ready.png" width="278" alt="The number 1 on the speech bubble means one answer is waiting."></p>

The dots mean the assistant is working. A number tells you how many answers are waiting. An exclamation mark means a request failed. Click the speech bubble to open the relevant request.

**A checkpoint is a pause you choose**, like the moment you finish a paragraph or a test passes. Click **Reach checkpoint** to see all the answers that are ready. If one question is holding you up, click **View early** on that request.

Click **Expand** to read the full answer and follow any source links. Press `Esc` once to return to the list and again to collapse the panel.

## Save a detour and return

If you think of something to do later, open **Detours & Recovery → New detour**. Jot down the idea, add a link if useful and click **Save detour**. To turn that note into a question later, click **Use in delegation** and edit the text before sending it.

<p align="center"><img src="images/detour.png" width="650" alt="A saved note about two figures appears above the reader's progress and next step."></p>

Click **Back to workbench** to see your last progress note and next step. They're still there even if you dismissed the reminder. Switching windows never marks a task as finished.

## History and local storage

Open **Delegation → History** to search past answers across tasks. With history on, **Delegation** restores the last five answers you opened for the current task when you restart. Any answers still waiting for a checkpoint also appear in the list, with their text hidden.

If you close the app while a request is running, IntentAware cancels it. You'll need to send it again after restarting.

<p align="center"><img src="images/history.png" width="780" alt="Searching for attention brings up an earlier answer and a link to the paper."></p>

By default, IntentAware saves questions, answers and sources in plain text in a local SQLite database under `%LOCALAPPDATA%\IntentAware`. To stop saving new answers, open **Settings → Delegation history**. To remove an existing entry, open **History** and click **Delete**.

## Troubleshooting

| What you see | What to try |
| --- | --- |
| The light stays gray | Check that you've saved a task and selected the right display. Check the allowlist, the model's image support and screenshot permission. |
| Screen analysis times out | Check the preview first. **Retry analysis** sends the same image again. Take a new screenshot if you've changed pages. |
| The provider can't search | Click **Edit request** and choose **Web search** or **Direct answer**. IntentAware won't send the question to another search service automatically. |
| The capture shortcut is unavailable | Choose another shortcut in Settings or use **Capture in 2 seconds**. |
| You see **Ready to deliver** but no answer | Click **Reach checkpoint** or **View early**. |

To try the app with a separate set of tasks, open PowerShell in the extracted folder and run `.\IntentAware.exe --data-dir .\trial`.
