[简体中文](MVP_DEMO.md)

# IntentAware offline demo

You're adding input checks to a command-line tool when a question comes up. How do you make an `argparse` option required?

In this demo, you'll save the question, return to the code and open a sample answer when you're ready. The app simulates the active window and uses a saved excerpt from the Python documentation. You can try the whole sequence offline without setting up a model.

## Windows 64-bit portable package

[Download and extract the portable app](../README.md#windows-64-bit). Open PowerShell in the folder containing `IntentAware.exe` and run the command below. It saves demo data in a separate folder called `demo-mvp`.

```powershell
.\IntentAware.exe --lang en --demo --condition D --data-dir demo-mvp
```

## Run from source

After [installing the dependencies](../README.md#run-from-source), run this command from the repository root with your virtual environment active.

```bash
python -m intentaware --lang en --demo --condition D --data-dir ./demo-mvp
```

## Walkthrough

1. Open **Experiments & Logs → Load demo example**. Review the sample task and click **Save changes**.
2. Click **Analyze activity**, then **Save as detour**. Open **Detours & Recovery** to see the saved question alongside the next step for your code.
3. Go to **Delegation**. Keep the sample question as written so it matches the saved excerpt. Click **Prepare request**, then **Confirm and submit**.
4. When you see **Ready to deliver**, the answer is still hidden. Click **Reach checkpoint** to read it and see the passage from the Python documentation.

[Windows user guide](GETTING_STARTED.en.md) · [Experiments and log analysis](../experiments/README.en.md)
