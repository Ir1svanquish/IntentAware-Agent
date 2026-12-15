"""Recompute the text-activity table from recorded model outputs, offline."""

import csv
from pathlib import Path

from .baseline import load_samples, run_baseline
from .metrics import VALID_LABELS, summarize


def scores():
    root = Path(__file__).parent
    samples = load_samples(root / "data" / "holdout_contexts.jsonl")
    with (root / "reviewed_activity.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    ids = {sample["id"] for sample in samples}
    if len(rows) != 60 or len(samples) != 60 or len(ids) != 60 or {row["id"] for row in rows} != ids:
        raise ValueError("Expected one prediction per review scenario")
    for row in rows:
        if any(row[key] not in VALID_LABELS for key in ("reference", "gpt", "deepseek")):
            raise ValueError(f"Invalid label for {row['id']}")
    rules = {item["id"]: item["predicted"] for item in run_baseline(samples)}
    for row in rows:
        row["rules"] = rules[row["id"]]
    return {
        method: summarize([
            {"id": row["id"], "expected": row["reference"], "predicted": row[method]}
            for row in rows
        ])
        for method in ("rules", "deepseek", "gpt")
    }


if __name__ == "__main__":
    for name, result in scores().items():
        alerts = result["false_alert"]
        print(f"{name}: {result['correct']}/{result['total']}, "
              f"macro-F1 {result['macro_f1']:.3f}, "
              f"potential false alerts {alerts['false_alerts']}/{alerts['should_not_alert']}")
