from __future__ import annotations

from time import monotonic

from textual.app import ComposeResult, events
from textual.containers import Horizontal, Vertical

from smassh.src.analysis import per_second, word_breakdown
from smassh.src.parser import data_parser
from smassh.src.stats_tracker import StatsTracker
from smassh.ui.widgets import BaseWindow
from smassh.ui.widgets.result import (
    RecentTrend,
    ResultHeader,
    ResultStrip,
    StatRow,
    ValueContainer,
    WordList,
    WpmGraph,
    next_test,
    repeat_test,
)
from smassh.ui.widgets.result.details import DETAILS_HEIGHT
from smassh.ui.widgets.typing.space import Space
from smassh.ui.widgets.typing.ticker import Ticker


class ResultBody(Vertical):
    """
    Column holding the result sections, stacked top to bottom
    """

    DEFAULT_CSS = """
    ResultBody {
        width: 90%;
        max-width: 110;
        height: auto;
    }

    ResultBody > * {
        margin-bottom: 1;
    }
    """


class ResultDetails(Horizontal):
    """
    Bottom row of the results, split into columns
    """

    DEFAULT_CSS = """
    ResultDetails {
        height: auto;
    }
    """


class ResultScreen(BaseWindow):
    """
    This screen will show the result of the typing test.
    E.g. Typing Chart, Accuracy, WPM etc.
    """

    DEFAULT_CSS = """
    ResultScreen {
        align: center middle;
    }
    """

    # keys pressed this soon after the results appear were meant for the test
    KEY_GUARD_SECONDS = 0.3

    # rows (with margins) each part needs; parts hide when the screen is shorter
    CORE_ROWS = 14  # header, big numbers, stat row and action strip
    GRAPH_ROWS = WpmGraph.HEIGHT + 1  # each section has a one-row bottom margin
    DETAILS_ROWS = DETAILS_HEIGHT + 1
    # below this width the trend column hides and the word list takes the row
    TREND_MIN_WIDTH = 100

    shown_at = 0.0

    def compose(self) -> ComposeResult:
        with ResultBody():
            yield ResultHeader()
            yield ValueContainer()
            yield StatRow()
            yield WpmGraph()
            with ResultDetails():
                yield WordList()
                yield RecentTrend()
            yield ResultStrip()

    def set_results(
        self,
        stats: StatsTracker,
        paragraph: str,
        failed: bool = False,
        reason: str | None = None,
    ) -> None:
        self.stats = stats
        self.shown_at = monotonic()
        self.query_one(ResultHeader).show(failed, reason)
        summary = data_parser.summary()
        self.query_one(ValueContainer).update_stats(stats, failed, summary)
        seconds = per_second(stats.checkpoints)
        self.query_one(StatRow).update_stats(stats, seconds)
        self.query_one(WpmGraph).show(seconds)
        self.query_one(WordList).show(word_breakdown(paragraph, stats.checkpoints))
        self.query_one(RecentTrend).show(summary, stats.wpm, failed)
        self.fit_to_size()

    def fit_to_size(self) -> None:
        """
        Hide the least important parts first when the screen is small
        """

        width, height = self.size
        self.query_one(ResultDetails).display = (
            height >= self.CORE_ROWS + self.GRAPH_ROWS + self.DETAILS_ROWS
        )
        self.query_one(RecentTrend).display = width >= self.TREND_MIN_WIDTH
        graph = self.query_one(WpmGraph)
        graph.display = graph.has_data and height >= self.CORE_ROWS + self.GRAPH_ROWS

    def on_resize(self) -> None:
        self.fit_to_size()

    async def handle_key(self, event: events.Key) -> bool:
        if monotonic() - self.shown_at < self.KEY_GUARD_SECONDS:
            return True

        if event.key in ("tab", "enter"):
            next_test(self)
            return True

        if event.key == "r":
            repeat_test(self)
            return True

        return await super().handle_key(event)

    def on_hide(self) -> None:
        space = self.screen.query_one(Space)
        if space.paragraph.spans:
            self.screen.query_one(Ticker).reset()
            space.restart()
