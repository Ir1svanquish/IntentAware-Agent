Language: [Chinese](README.md) | **English**

# Documentation

- [Windows user guide](GETTING_STARTED.en.md) covers model setup, focus controls, background questions, local storage and troubleshooting. [简体中文](GETTING_STARTED.md)
- [Offline demo](MVP_DEMO.en.md).
- [Evaluation](../experiments/README.en.md) covers activity classification, answer quality and the timing study.
- [Shared models](../src/intentaware/contracts/models.py) and [interfaces](../src/intentaware/contracts/interfaces.py): values exchanged by modules.
- [Foreground observation and task monitor](../src/intentaware/activity/): platform adapters, stable sampling, pause, and exclusions.
- [Local recognition](../src/intentaware/nlp/local.py): task inference from titles and activity classification.
- [Session coordinator](../src/intentaware/session.py): background execution, state updates and event recording.
- [Tests](../tests/README.en.md): automated verification entry points.
