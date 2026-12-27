from __future__ import annotations

from typing import ClassVar

from rich.text import Text
from textual.widgets import Static

from smassh.src.analysis import WordBreakdown
from smassh.src.chart import sparkline
from smassh.src.history import HistorySummary

DETAILS_HEIGHT = 3


class WordList(Static):
    """
    Words worth practising: the slowest and the most mistyped ones
    """

    DEFAULT_CSS = f"""
    WordList {{
        width: 1fr;
        height: {DETAILS_HEIGHT};
        padding: 0 2;
    }}
    """

    COMPONENT_CLASSES: ClassVar[set[str]] = {"--title", "--word", "--count"}

    def _row(self, title: str, words: list[tuple[str, int]], unit: str) -> Text:
        title_style = self.get_component_rich_style("--title")
        word_style = self.get_component_rich_style("--word")
        count_style = self.get_component_rich_style("--count")

        row = Text(f"{title:<10}", title_style, no_wrap=True, overflow="ellipsis")
        if not words:
            row.append("none", count_style)

        for index, (word, count) in enumerate(words):
            if index:
                row.append("  ")
            row.append(word, word_style)
            row.append(f" {unit.format(count)}", count_style)

        return row

    def show(self, breakdown: WordBreakdown) -> None:
        self.update(
            Text("\n").join(
                [
                    Text("words to practise", self.get_component_rich_style("--title")),
                    self._row("slowest", breakdown.slowest, "{}wpm"),
                    self._row("mistyped", breakdown.mistyped, "×{}"),
                ]
            )
        )


class RecentTrend(Static):
    """
    Speed of recent passing tests of the same mode, ending with this one if it passed
    """

    DEFAULT_CSS = f"""
    RecentTrend {{
        width: 1fr;
        height: {DETAILS_HEIGHT};
        padding: 0 2;
        text-align: right;
    }}
    """

    COMPONENT_CLASSES: ClassVar[set[str]] = {"--title", "--past", "--now"}

    def show(self, summary: HistorySummary, wpm: int, failed: bool) -> None:
        title_style = self.get_component_rich_style("--title")

        if not summary.has_history:
            self.update(
                Text.assemble(
                    ("recent tests", title_style), "\n", "first test in this mode"
                )
            )
            return

        past_style = self.get_component_rich_style("--past")
        count = len(summary.recent_wpm)

        if failed:  # a failed run stays out of the trend
            title = f"last {count} tests"
            bars = Text(sparkline(summary.recent_wpm), past_style)
        else:
            title = f"last {count} tests + this one"
            spark = sparkline([*summary.recent_wpm, wpm])
            bars = Text.assemble(
                (spark[:-1], past_style),
                " ",
                (spark[-1], self.get_component_rich_style("--now")),
            )

        self.update(
            Text.assemble(
                (title, title_style),
                "\n",
                bars,
                "\n",
                (f"avg {summary.avg_wpm} · best {summary.best_wpm} wpm", title_style),
            )
        )
