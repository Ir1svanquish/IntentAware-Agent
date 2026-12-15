"""Keep candidate labels separate from the recorded evaluation."""

from experiments.review_scores import scores


def test_published_activity_table():
    observed = {
        method: (
            result["total"], result["correct"], round(result["macro_f1"], 3),
            result["false_alert"]["false_alerts"], result["false_alert"]["should_not_alert"],
        )
        for method, result in scores().items()
    }
    assert observed == {
        "rules": (60, 19, 0.226, 27, 29),
        "deepseek": (60, 58, 0.967, 0, 29),
        "gpt": (60, 58, 0.966, 1, 29),
    }
