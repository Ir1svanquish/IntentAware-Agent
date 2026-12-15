[简体中文](README.md) · [Home](../README.md)

# Evaluation

## Recognising activity

Two reviewers labelled 60 Chinese text scenarios and agreed on 59. They resolved their one disagreement before scoring. Saving examples of slide layouts (`holdout-019`) was useful but optional. The original candidate file still labels it necessary.

| Method | Correct | Macro-F1 | Potential false alerts |
| --- | ---: | ---: | ---: |
| Keyword rules | 19/60 | 0.226 | 27/29 |
| DeepSeek-V4.1-Flash | 58/60 | 0.967 | 0/29 |
| gpt-6.2-sol | 58/60 | 0.966 | 1/29 |

We counted a potential false alert when a method labelled progress or necessary preparation as optional or unclear. No keyword rule matched 54 descriptions. Both models missed the slide example. The tasks resemble the separate 40 development examples. Full-screen recognition still needs its own evaluation.

Run these commands from the repository root with Python 3.11 or later.

```bash
python -m experiments.review_scores
python -m experiments.evaluate isolate tests/fixtures/nlp_samples.jsonl experiments/data/holdout_contexts.jsonl
```

The first command reruns the keyword rules and scores [recorded predictions](reviewed_activity.csv) against the final labels. It makes no network requests. Both model runs used `classify_v1@0d676046` with one scenario per context. DeepSeek needed one retry and did not expose per-case latency or usage. The second command checks for exact overlap. Running `baseline` on the original [candidates](data/README.md) instead uses the draft labels and gives 0.227.

## Checking answers

Two reviewers gave 40 answers a mean usefulness score of 4.84/5. Source support averaged 4.04/5 across 37 rated answers. Both reviewers had trouble opening 12 of 77 source entries. A useful answer can still leave the reader with work to verify a claim.

## Choosing when to deliver

In a separate browser study, 16 sessions each covered four conditions. Users handled the question themselves (G), saved it (P), or received an answer immediately (I) or at a checkpoint (D). We paired D and I within each session. Users made 91 of 96 planning choices correctly with deferred answers and 79 of 96 with immediate answers. The median paired difference was 4.81 seconds less for plan confirmation and 5.70 seconds more for the subsequent response. The total time difference was inconclusive.

The study measured short planning tasks with early viewing disabled. It cannot establish a long-term effect on attention. The desktop log commands below measure a separate workflow. Raw session data and completed review forms remain private.

[Inspect the four planning tasks, protocol and scoring code](planning/README.md)

## Desktop event logs

Use `--demo` or specify `--condition` to see **Experiments & Logs**. Export the current run before changing conditions. Replace `events.jsonl` with the exported file.

```bash
python -m experiments.evaluate check events.jsonl
python -m experiments.evaluate events events.jsonl
```

Match `delegation_completed` and `delegation_delivered` by job ID to measure the wait after an answer is ready. The desktop recovery measure runs from `distraction_prompted` to an observed `effective_edit` on the same task. Clicking Resume alone does not establish that work resumed.

[Offline walkthrough](../docs/MVP_DEMO.en.md) · [Windows user guide](../docs/GETTING_STARTED.en.md)
