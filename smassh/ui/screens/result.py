from textual.app import ComposeResult
from textual.containers import Vertical

from smassh.src.stats_tracker import StatsTracker
from smassh.ui.widgets import BaseWindow
from smassh.ui.widgets.result import ResultStrip, ValueContainer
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

    def compose(self) -> ComposeResult:
        with ResultBody():
            yield ValueContainer()
            yield ResultStrip()

    def set_results(self, stats: StatsTracker, failed: bool = False) -> None:
        self.stats = stats
        self.query_one(ValueContainer).update_stats(stats, failed)

    def on_hide(self) -> None:
        space = self.screen.query_one(Space)
        if space.paragraph.spans:
            self.screen.query_one(Ticker).reset()
            space.restart()
