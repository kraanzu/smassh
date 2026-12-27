"""
Pure calculations over saved test results, for comparing a new result with past ones
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import fmean
from typing import Any

Report = dict[str, Any]

RECENT_TESTS = 10


def passed(tests: list[Report]) -> list[Report]:
    """
    Tests that did not fail; entries saved before failures were recorded count as passed
    """

    return [test for test in tests if not test.get("failed", False)]


@dataclass(frozen=True)
class HistorySummary:
    """
    How earlier passing tests of the same mode went
    """

    best_wpm: int | None
    best_accuracy: int | None
    avg_wpm: int | None  # over the last RECENT_TESTS passing tests
    avg_accuracy: int | None
    recent_wpm: list[int]  # oldest first

    @property
    def has_history(self) -> bool:
        return self.best_wpm is not None

    def beats_best_wpm(self, wpm: int, failed: bool) -> bool:
        return not failed and wpm > (self.best_wpm or 0)

    def beats_best_accuracy(self, accuracy: int, failed: bool) -> bool:
        return not failed and accuracy > (self.best_accuracy or 0)


def summarize(tests: list[Report]) -> HistorySummary:
    """
    Summarize earlier tests, oldest first, of one mode and count
    """

    tests = passed(tests)
    recent = tests[-RECENT_TESTS:]

    def average(key: str) -> int | None:
        return round(fmean(test[key] for test in recent)) if recent else None

    return HistorySummary(
        best_wpm=max((test["wpm"] for test in tests), default=None),
        best_accuracy=max((test["accuracy"] for test in tests), default=None),
        avg_wpm=average("wpm"),
        avg_accuracy=average("accuracy"),
        recent_wpm=[test["wpm"] for test in recent],
    )
