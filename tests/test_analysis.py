from smassh.src.analysis import (
    CharCounts,
    char_counts,
    consistency,
    per_second,
    word_breakdown,
)
from smassh.src.stats_tracker import CheckPoint, Match


def press(letter: str, position: int, match: Match, elapsed: float) -> CheckPoint:
    checkpoint = CheckPoint(letter, position, match)
    checkpoint.add_elapsed(elapsed)
    return checkpoint


def correct_run(text: str, start: float, step: float, offset: int = 0):
    """Checkpoints for typing `text` correctly, one key every `step` seconds"""
    return [
        press(letter, offset + i + 1, Match.MATCH, start + i * step)
        for i, letter in enumerate(text)
    ]


def test_per_second_reports_raw_burst_and_cumulative_wpm_for_each_full_second():
    # 10 correct keys in second 0, 5 correct keys in second 1, a stray key in second 2
    checkpoints = correct_run("aaaaaaaaaa", 0.0, 0.09)
    checkpoints += correct_run("bbbbb", 1.0, 0.19, offset=10)
    checkpoints += correct_run("c", 2.5, 0.1, offset=15)

    seconds = per_second(checkpoints)

    # the final partial second (2.0 - 2.5) is dropped
    assert [s.raw for s in seconds] == [120, 60]
    # cumulative: 10 chars in 1s -> 120, 15 chars in 2s -> 90
    assert [s.wpm for s in seconds] == [120, 90]
    assert [s.errors for s in seconds] == [0, 0]


def test_per_second_counts_wrong_keys_as_errors_but_not_towards_net_wpm():
    checkpoints = correct_run("aaaaaaaa", 0.0, 0.1)
    checkpoints += [
        press("a", 9, Match.MISMATCH, 0.85),
        press("a", 10, Match.MISMATCH, 0.9),
    ]
    checkpoints += correct_run("b", 1.2, 0.1, offset=10)

    [second] = per_second(checkpoints)

    assert (second.raw, second.wpm, second.errors) == (120, 96, 2)


def test_per_second_is_empty_without_keystrokes():
    assert per_second([]) == []


def test_consistency_is_100_for_a_perfectly_steady_typist():
    assert consistency([60, 60, 60]) == 100


def test_consistency_drops_with_coefficient_of_variation():
    # mean 60, population std dev 30 -> CV 50%
    assert consistency([30, 90, 30, 90]) == 50


def test_consistency_never_goes_below_zero():
    assert consistency([0, 0, 300]) == 0


def test_consistency_is_unknown_with_fewer_than_two_seconds():
    assert consistency([80]) is None
    assert consistency([0, 0]) is None


def test_char_counts_tracks_every_deleted_character_including_whole_words():
    checkpoints = [
        press("a", 1, Match.MATCH, 0.1),
        press("b", 2, Match.MATCH, 0.2),
        press("c", 3, Match.MISMATCH, 0.3),
        press("", 2, Match.BACKSPACE, 0.4),  # backspace deletes one character
        press("", 0, Match.BACKSPACE, 0.5),  # ctrl+w deletes the remaining two
        press("a", 1, Match.MATCH, 0.6),
    ]

    assert char_counts(checkpoints) == CharCounts(correct=3, incorrect=1, backspaced=3)


def type_words(paragraph: str, steps: dict[int, float]) -> list[CheckPoint]:
    """Type `paragraph` correctly; letters of word N are `steps[N]` seconds apart"""
    checkpoints, elapsed, word = [], 0.0, 0
    for index, letter in enumerate(paragraph):
        if letter == " ":
            word += 1
        checkpoints.append(press(letter, index + 1, Match.MATCH, elapsed))
        elapsed += steps.get(word, 0.1)
    return checkpoints


def test_slowest_words_are_ranked_by_speed_and_skip_one_letter_words():
    paragraph = "the quick fox a"
    checkpoints = type_words(paragraph, {0: 0.1, 1: 0.5, 2: 0.25, 3: 9.0})

    breakdown = word_breakdown(paragraph, checkpoints)

    # wpm = (letters - 1) / 5 * 60 / seconds from first to last letter
    assert breakdown.slowest == [("quick", 24), ("fox", 48), ("the", 120)]


def test_slowest_words_skip_a_word_the_test_ended_in_the_middle_of():
    paragraph = "the quick"
    checkpoints = type_words("the qu", {1: 5.0})

    assert word_breakdown(paragraph, checkpoints).slowest == [("the", 120)]


def test_mistyped_words_count_corrected_mistakes_and_add_up_repeats():
    paragraph = "fox ran fox"
    checkpoints = [
        press("f", 1, Match.MISMATCH, 0.1),
        press("", 0, Match.BACKSPACE, 0.2),
        press("f", 1, Match.MATCH, 0.3),
        press("o", 2, Match.MATCH, 0.4),
        press("x", 3, Match.MATCH, 0.5),
        press(" ", 4, Match.MATCH, 0.6),
        press("r", 5, Match.MATCH, 0.7),
        press("a", 6, Match.MATCH, 0.8),
        press("n", 7, Match.MATCH, 0.9),
        press(" ", 8, Match.MISMATCH, 1.0),  # a wrong space is not a word mistake
        press("f", 9, Match.MATCH, 1.1),
        press("o", 10, Match.MISMATCH, 1.2),
        press("x", 11, Match.MATCH, 1.3),
    ]

    assert word_breakdown(paragraph, checkpoints).mistyped == [("fox", 2)]


def test_word_breakdown_keeps_only_the_top_three():
    paragraph = "aa bb cc dd"
    checkpoints = type_words(paragraph, {0: 0.1, 1: 0.2, 2: 0.3, 3: 0.4})

    assert [word for word, _ in word_breakdown(paragraph, checkpoints).slowest] == [
        "dd",
        "cc",
        "bb",
    ]
