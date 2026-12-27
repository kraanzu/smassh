from __future__ import annotations

from typing import ClassVar

from rich.console import RenderableType
from rich.text import Text
from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import Static

from smassh.src.big_digits import big_digits
from smassh.src.history import HistorySummary
from smassh.src.stats_tracker import StatsTracker


class ValueLabel(Widget):
    """
    Label Widgets for values in result screen
    """

    DEFAULT_CSS = """
    ValueLabel {
        height: auto;
        width: 100%;
        text-align: center;
    }
    """

    COMPONENT_CLASSES: ClassVar[set[str]] = {"--personal-best"}

    best = False

    def __init__(self, text: str, **kwargs) -> None:
        self.text = Text(text)
        super().__init__(**kwargs)

    def set_best(self, is_best: bool) -> None:
        self.best = is_best
        self.refresh()

    def render(self) -> RenderableType:
        style = self.get_component_rich_style("--personal-best")
        best_icon = Text(" 󱟜 " if self.best else "", style=style)
        return self.text + best_icon


class AutoVertical(Widget):
    DEFAULT_CSS = """
    AutoVertical {
        layout: vertical;
        margin: 1;
        height: auto;
        width: 30;  /* fits "-100 vs best · -100 vs avg" */
    }
    """


class Value(Static):
    """
    Widget to show result values in a large, thick font
    """

    DEFAULT_CSS = """
    Value {
        height: 3;
        width: 100%;
        text-align: center;
    }
    """

    def show_number(self, number: int) -> None:
        self.update("\n".join(big_digits(str(number))))


class Delta(Static):
    """
    How a value compares with past tests, e.g. "+4 vs best · -2 vs avg"
    """

    DEFAULT_CSS = """
    Delta {
        height: 1;
        width: 100%;
        text-align: center;
    }
    """

    COMPONENT_CLASSES: ClassVar[set[str]] = {"--up", "--down", "--same"}

    def _change(self, value: int, past: int) -> Text:
        diff = value - past
        if diff > 0:
            return Text(f"+{diff}", self.get_component_rich_style("--up"))
        if diff < 0:
            return Text(f"-{-diff}", self.get_component_rich_style("--down"))
        return Text("±0", self.get_component_rich_style("--same"))

    def compare(self, value: int, best: int | None, avg: int | None) -> None:
        if best is None or avg is None:
            return self.update("")

        self.update(
            Text.assemble(
                self._change(value, best),
                " vs best · ",
                self._change(value, avg),
                " vs avg",
            )
        )


class ValueContainer(Static):
    """
    Container widget that holds all the Values
    """

    DEFAULT_CSS = """
    ValueContainer {
        layout: horizontal;
        margin: 0 2;
        height: auto;
        width: 100%;
        align: center middle;
    }
    """

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.wpm = Value()
        self.accuracy = Value()

    def update_stats(
        self, stats: StatsTracker, failed: bool, summary: HistorySummary
    ) -> None:
        wpm_label = self.query_one("#wpm_label", expect_type=ValueLabel)
        wpm_label.set_best(summary.beats_best_wpm(stats.wpm, failed))

        acc_label = self.query_one("#acc_label", expect_type=ValueLabel)
        acc_label.set_best(summary.beats_best_accuracy(stats.accuracy, failed))

        wpm_delta = self.query_one("#wpm_delta", expect_type=Delta)
        acc_delta = self.query_one("#acc_delta", expect_type=Delta)
        if summary.has_history:
            wpm_delta.compare(stats.wpm, summary.best_wpm, summary.avg_wpm)
            acc_delta.compare(
                stats.accuracy, summary.best_accuracy, summary.avg_accuracy
            )
        else:
            wpm_delta.update("first test in this mode")
            acc_delta.compare(stats.accuracy, None, None)

        self.set_class(failed, "failed")
        self.wpm.show_number(stats.wpm)
        self.accuracy.show_number(stats.accuracy)

    def compose(self) -> ComposeResult:
        with AutoVertical():
            yield ValueLabel("WPM", id="wpm_label")
            yield self.wpm
            yield Delta(id="wpm_delta")

        with AutoVertical():
            yield ValueLabel("ACC", id="acc_label")
            yield self.accuracy
            yield Delta(id="acc_delta")
