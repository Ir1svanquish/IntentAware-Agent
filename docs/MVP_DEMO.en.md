[简体中文](MVP_DEMO.md)

# IntentAware offline demo

Use simulated window activity and a preset documentation excerpt to try saving a detour, resuming a task, and receiving an answer at a checkpoint. The demo runs offline without model setup.

## Windows 64-bit portable package

Follow the [Windows download steps](../README.en.md#windows-64-bit) to get **IntentAware-Windows-x64.zip** from GitHub Actions. Extract the entire ZIP, open the `IntentAware` folder, and double-click `IntentAware.exe` to open the workbench. Keep the whole folder, including `_internal`, when moving the app.

To load the offline example, open PowerShell in the folder containing `IntentAware.exe`.

```powershell
.\IntentAware.exe --lang en --demo --condition D --data-dir demo-mvp
```

## Run from source

Follow the [source setup steps](../README.en.md#run-from-source), then use the virtual environment's Python to run this command from the repository root.

```bash
python -m intentaware --lang en --demo --condition D --data-dir ./demo-mvp
```

## Walkthrough

1. Open **Experiments & Logs → Load demo example**, then select **Save changes** to save the sample task, next step, and confirmed progress.
2. Select **Analyze activity**, then **Save as detour** next to the assessment. Open **Detours & Recovery** to see the confirmed progress and next step.
3. Open **Delegation → Prepare request → Confirm and submit**. Wait for the sample question to show **Ready to deliver**.
4. Select **Reach checkpoint** to see the answer, documentation excerpt, and source.

[User guide (Chinese)](GETTING_STARTED.md) · [Experiments and log analysis](../experiments/README.en.md)
