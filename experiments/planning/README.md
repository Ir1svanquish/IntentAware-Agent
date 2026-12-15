# How we measured a return to planning

The v4 study asked readers to keep track of a changing plan while answering a separate price question. The [four tasks](tasks.json) use fictional conversations about a ferry trip, an office lunch, a film screening and a workshop. Each scenario includes eight choices, the answer key and four offers. The answer keys are for scoring. Keep them out of any participant display.

## One round

1. Read the first messages and make two choices. A separate request then asks which offer can cover a given quantity at the lowest total price.
2. In **G**, handle the question independently. In **P**, save it for confirmation. In **I** and **D**, ask the same type of question in the background. **I** makes the answer available as soon as it is ready. **D** waits until the plan is confirmed, or longer if the answer is still pending. The study disables early viewing in D.
3. Make three more choices, read the update and make the final three choices. Confirm the plan, then select an offer. Compare whole bundles, rounding the number of bundles up before multiplying by the price.

Each session includes all four conditions. For session number `n` starting at one, select `orders[(n-1) % 12]` and `rotation[(n-1) % 4]` from the task file. Read the two sequences together to pair condition and scenario at each position.

## Scoring

Run `python -m experiments.planning.example` from the repository root. It uses a [synthetic trace](example.py) and the [round scorer](metrics.py) without reading local study files, calling a model or recording the desktop.

The example shows a prompt at 3 seconds, a return to planning at 7, confirmation at 23 and a final answer at 29. The prompt-to-confirmation interval is 20 seconds and includes the 4 seconds before the first subsequent choice. The answer takes another 6 seconds. The ferry order costs HK$238 with offer C.

For the [reported comparison](../README.en.md), subtract I from D within each session for the prompt-to-confirmation interval (`post_prompt_s`). Take the median of those differences. For the 16 recorded sessions, the interval for that median uses the fourth and thirteenth sorted differences. Post-interruption accuracy counts the six choices after the prompt (`after_correct`). The desktop event log uses a different definition of recovery.

The example illustrates the calculation only. Raw session traces, model replies and individual feedback stay private. The aggregate study results cannot be reconstructed from this example.
