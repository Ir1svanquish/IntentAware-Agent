[Home](../README.md) · **English** · [简体中文](GETTING_STARTED.md)

# IntentAware on Windows

[Download the portable app](../README.md#windows-64-bit) or [run from source](../README.md#run-from-source). The default language is English. To change it, open **Settings → Interface language**, choose a language and restart. **Settings → Appearance** changes the theme immediately.

## Your first task

1. Open **Workbench → Edit task**. If the task form is already open, start there.
2. Name the work and write a next step you could follow after a break. For example, use “Fix the CSV importer” and “Reproduce the quoted comma failure in main.py.”
3. Enter a short note under **Confirmed progress**. “The sample fails on line 14” is more useful than “Started debugging.” Select **Save changes**.
4. Click **Start focus**. The workbench minimizes and the focus signal appears. Drag the light or its text to move it. Click the pencil to correct the task without leaving your current app.

Task notes, detours and recovery work without a model. To try a complete sequence with simulated recognition and a preset answer, use the [offline demo](MVP_DEMO.en.md).

## Choose a model

Open **Settings → AI models**. A compatible service must accept OpenAI-style Chat Completions. Use the base URL supplied by your provider, including its API version path. Remote services require HTTPS. A server running on your own machine can use HTTP on localhost.

| Goal | Steps |
| --- | --- |
| Use one model for both features | Click **Configure vision model**, choose an image-capable model and check **Also use for delegation**. |
| Use different models | Configure vision separately. In the delegation row, click **Set up model** and leave sharing off. |
| Ask questions without sending images | Configure delegation only and leave **Also use for screen recognition** unchecked. |

Enter the API key if required and select **Load models**. Type to filter the list. If your provider has no model listing endpoint, enter the exact model ID. The example below uses a placeholder ID.

<p align="center"><img src="images/model-setup.png" width="540" alt="Example settings for a local image-capable model shared with delegation."></p>

Select **Apply**. Check the destination before approving visual analysis. If you already use the Codex CLI, its separate settings can load the models available to your signed-in account.

## Recognition and alerts

**Automatic** checks the foreground title first. A specific project, paper or reference title can give enough evidence locally. In other cases, an image-capable model can assess the selected display against your goal and next step.

- Automatic uploads use an image up to 1,280 pixels on its longest side. Automatic requests are spaced at least eight seconds apart. A change within the same window must settle for two seconds and is subject to a 15-second interval.
- Returning to an unchanged view can reuse one of six recent assessments for up to 90 seconds. Pausing recognition or changing the task, model or allowlist clears them.
- Open **Focus details** to pause sampling while you inspect the evidence or choose a display. Select **Pause recognition** to stop automatic recognition. Opening the workbench also suspends sampling while it is visible.
- In **Manual** mode, use **Capture in 2 seconds** or press `Ctrl+Alt+F8`. Change the shortcut in **Settings → Full-display recognition**. A manual capture requests a fresh assessment when a visual model is configured.

**Before sharing a screen**, close sensitive windows on the selected display. **Settings → Capture allowlist** accepts one executable per line, such as `Code.exe`. An empty list allows all apps subject to the built-in exclusions. An allowlist limits when capture can run. The image still includes other visible windows on that display.

The signal reflects available evidence. Quiet reading can resemble inactivity. If the red reminder interrupts a long reading session, increase the inactivity interval or disable the sound in **Settings → Focus alerts**.

## Ask a question and choose when to read

Open the speech bubble, include the subject and any details the assistant needs, then select **Submit request**. The assistant does not automatically see your progress notes or earlier answers.

For a custom API, **Direct answer** sends the question to the model. **Model search** requests the provider's own retrieval tool. **Web search** can send the question to DuckDuckGo and Wikipedia and retrieve up to two public pages for excerpts. For some Python standard library questions, the app can fetch official documentation directly. Web search resets to Direct answer after submission.

<p align="center"><img src="images/signal-ready.png" width="278" alt="A green focus signal with one answer waiting on the speech bubble."></p>

The speech bubble shows an ellipsis while work is running, a number for waiting answers or an exclamation mark for a failure. Click it to jump to the request. The default delivery mode waits for **Reach checkpoint**, which you select when ready. **View early** reveals one answer sooner. Use **Expand** to read and follow the source links. Press `Esc` to return to the list, then again to collapse the panel.

## Save a detour and return

In **Detours & Recovery → New detour**, record the idea, an optional URL and why it matters. Select **Save detour**. To ask about it later, select **Use in delegation** and review the question before sending it.

<p align="center"><img src="images/detour.png" width="650" alt="Saved activity, paper link and the next step for resuming a reading task."></p>

Select **Back to workbench** from the return prompt. If you dismissed the prompt, **Resume main task** brings back the last confirmed progress and next step. The app does not mark work complete based on a window switch.

## History and local storage

In everyday mode, **Delegation → History** searches delivered answers across tasks. On restart, the current task restores its five most recent delivered answers and all completed requests still awaiting delivery. Closing the app cancels running requests. They are not submitted again automatically.

<p align="center"><img src="images/history.png" width="780" alt="Searching for an answer by topic and opening its original source."></p>

The default Windows data folder is `%LOCALAPPDATA%\IntentAware`. The local SQLite database stores completed questions, answers and sources in plain text by default. **Settings → Delegation history** controls future saves. Existing entries remain until you delete them from History.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The light stays gray | Confirm a main task, check the selected display and allowlist, then verify that the model accepts images and has screenshot permission. |
| The service times out | Review the displayed screenshot. **Retry analysis** sends that same image again. Take a fresh capture if you have changed pages. |
| The provider cannot search | Try **Web search** for public material or **Direct answer** for a question that needs no lookup. |
| The capture shortcut is unavailable | Choose a different shortcut in Settings or use the capture button. |
| A completed answer is hidden | Open the speech bubble and select **Reach checkpoint** or **View early**. |

For a separate test workspace, run `.\IntentAware.exe --data-dir .\trial` from the extracted folder in PowerShell.
