from __future__ import annotations

from time import monotonic

from textual.app import ComposeResult, events
from textual.containers import Vertical

from smassh.src.analysis import per_second
from smassh.src.stats_tracker import StatsTracker
from smassh.ui.widgets import BaseWindow
from smassh.ui.widgets.result import (
    ResultHeader,
    ResultStrip,
    StatRow,
    ValueContainer,
    WpmGraph,
    next_test,
    repeat_test,
)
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

    shown_at = 0.0

    def compose(self) -> ComposeResult:
        with ResultBody():
            yield ResultHeader()
            yield ValueContainer()
            yield StatRow()
            yield WpmGraph()
            yield ResultStrip()

    def set_results(
        self, stats: StatsTracker, failed: bool = False, reason: str | None = None
    ) -> None:
        self.stats = stats
        self.shown_at = monotonic()
        self.query_one(ResultHeader).show(failed, reason)
        self.query_one(ValueContainer).update_stats(stats, failed)
        self.query_one(StatRow).update_stats(stats)
        self.query_one(WpmGraph).show(per_second(stats.checkpoints))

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
