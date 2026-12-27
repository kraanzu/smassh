from smassh.src.history import summarize


def entry(wpm: int, accuracy: int = 90, failed: bool = False) -> dict:
    return {"wpm": wpm, "accuracy": accuracy, "failed": failed}


def test_best_ignores_failed_tests():
    history = [entry(50, 95), entry(120, 99, failed=True), entry(60, 91)]

    summary = summarize(history)

    assert (summary.best_wpm, summary.best_accuracy) == (60, 95)


def test_entries_saved_before_failures_were_recorded_count_as_passed():
    assert summarize([{"wpm": 70, "accuracy": 93}]).best_wpm == 70


def test_there_is_no_best_without_a_passing_test():
    summary = summarize([entry(80, failed=True)])

    assert (summary.best_wpm, summary.best_accuracy) == (None, None)


def test_a_result_beats_the_best_only_when_it_passed_and_is_higher():
    summary = summarize([entry(60, 95)])

    assert summary.beats_best_wpm(61, failed=False)
    assert not summary.beats_best_wpm(60, failed=False)
    assert not summary.beats_best_wpm(90, failed=True)
    assert summary.beats_best_accuracy(96, failed=False)
    assert not summary.beats_best_accuracy(99, failed=True)


def test_the_first_passing_result_is_a_new_best():
    assert summarize([]).beats_best_wpm(40, failed=False)
