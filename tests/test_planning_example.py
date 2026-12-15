from experiments.planning.example import example


def test_planning_intervals_and_whole_bundle_prices():
    assert example() == {
        "resume_s": 4, "post_prompt_s": 20, "side_s": 6, "elapsed_s": 29,
        "after_correct": 6, "side_key": "C", "costs": [260, 249, 238, 250],
    }
