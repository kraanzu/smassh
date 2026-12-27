"""
Pure calculations over keystroke checkpoints, used by the result screen
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import fmean, pstdev

from .stats_tracker import CheckPoint, Match

CHARS_PER_WORD = 5


@dataclass(frozen=True)
class Second:
    """
    Typing speed during one full second of a test
    """

    wpm: int  # net speed from the start of the test up to the end of this second
    raw: int  # speed of every key pressed within this second
    errors: int  # incorrect keys pressed within this second


def _typed(checkpoint: CheckPoint) -> bool:
    return checkpoint.correct in (Match.MATCH, Match.MISMATCH)


def _to_wpm(chars: int, seconds: float) -> int:
    return round(chars / CHARS_PER_WORD * 60 / seconds)


def per_second(checkpoints: list[CheckPoint]) -> list[Second]:
    """
    Split a test into full seconds; the final partial second is dropped
    """

    if not checkpoints:
        return []

    full_seconds = math.floor(checkpoints[-1].elapsed)
    typed = [0] * full_seconds
    correct = [0] * full_seconds
    errors = [0] * full_seconds

    for checkpoint in checkpoints:
        bucket = math.floor(checkpoint.elapsed)
        if bucket >= full_seconds or not _typed(checkpoint):
            continue

        typed[bucket] += 1
        if checkpoint.correct == Match.MATCH:
            correct[bucket] += 1
        else:
            errors[bucket] += 1

    seconds = []
    correct_so_far = 0
    for index in range(full_seconds):
        correct_so_far += correct[index]
        seconds.append(
            Second(
                wpm=_to_wpm(correct_so_far, index + 1),
                raw=_to_wpm(typed[index], 1),
                errors=errors[index],
            )
        )

    return seconds


def consistency(raw_speeds: list[int]) -> int | None:
    """
    How steady the typing was: 100 minus the coefficient of variation of the
    raw speed of each second, clamped to 0-100. None when it can't be measured
    """

    if len(raw_speeds) < 2:
        return None

    mean = fmean(raw_speeds)
    if mean == 0:
        return None

    variation = pstdev(raw_speeds) / mean * 100
    return max(0, round(100 - variation))


@dataclass(frozen=True)
class CharCounts:
    """
    Keys pressed during a test
    """

    correct: int
    incorrect: int
    backspaced: int  # characters deleted, by backspace or by whole word


def char_counts(checkpoints: list[CheckPoint]) -> CharCounts:
    """
    Count correct and incorrect key presses, and the characters deleted
    """

    correct = incorrect = backspaced = 0
    position = 0

    for checkpoint in checkpoints:
        if checkpoint.correct == Match.MATCH:
            correct += 1
        elif checkpoint.correct == Match.MISMATCH:
            incorrect += 1
        elif checkpoint.correct == Match.BACKSPACE:
            backspaced += position - checkpoint.position

        position = checkpoint.position

    return CharCounts(correct, incorrect, backspaced)


@dataclass(frozen=True)
class WordBreakdown:
    """
    Words worth practising: the slowest (word, wpm) and most mistyped (word, mistakes)
    """

    slowest: list[tuple[str, int]]
    mistyped: list[tuple[str, int]]


@dataclass
class _WordAttempt:
    text: str
    first: float | None = None
    last: float = 0.0
    mistakes: int = 0
    finished: bool = False


def _word_index(paragraph: str) -> tuple[list[_WordAttempt], list[int | None]]:
    """
    The words of a paragraph and, for each character, which word it belongs to
    """

    words: list[_WordAttempt] = []
    owner: list[int | None] = []

    for word in paragraph.split(" "):
        if word:
            words.append(_WordAttempt(word))
            owner.extend([len(words) - 1] * len(word))
        owner.append(None)  # the space after the word

    return words, owner


def word_breakdown(
    paragraph: str, checkpoints: list[CheckPoint], top: int = 3
) -> WordBreakdown:
    """
    The `top` slowest and most mistyped words of `paragraph`. Speed is measured
    from the first to the last letter of a finished word, so one-letter words
    are skipped; every wrong key counts as a mistake, even if it was corrected.
    """

    words, owner = _word_index(paragraph)

    for checkpoint in checkpoints:
        if not _typed(checkpoint):
            continue

        index = checkpoint.position - 1
        word_id = owner[index] if index < len(owner) else None
        if word_id is None:
            continue

        word = words[word_id]
        if word.first is None:
            word.first = checkpoint.elapsed
        word.last = checkpoint.elapsed
        word.mistakes += checkpoint.correct == Match.MISMATCH
        # the owner list always ends with a space, so this never overflows
        word.finished = word.finished or owner[index + 1] is None

    slowest: dict[str, int] = {}
    mistyped: dict[str, int] = {}

    for word in words:
        if word.mistakes:
            mistyped[word.text] = mistyped.get(word.text, 0) + word.mistakes

        if not word.finished or len(word.text) < 2 or word.first is None:
            continue

        span = word.last - word.first
        if span <= 0:
            continue

        wpm = _to_wpm(len(word.text) - 1, span)
        slowest[word.text] = min(wpm, slowest.get(word.text, wpm))

    return WordBreakdown(
        slowest=sorted(slowest.items(), key=lambda item: item[1])[:top],
        mistyped=sorted(mistyped.items(), key=lambda item: -item[1])[:top],
    )
