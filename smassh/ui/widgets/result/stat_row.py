from __future__ import annotations

from typing import ClassVar

from rich.console import RenderableType
from rich.text import Text
from textual.app import ComposeResult
from textual.widget import Widget

from smassh.src.analysis import char_counts, consistency, per_second
from smassh.src.stats_tracker import StatsTracker


def format_duration(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f}s"

    minutes, seconds = divmod(round(seconds), 60)
    return f"{minutes}m {seconds:02d}s"


class StatItem(Widget):
    """
    A small label with its value underneath
    """

    DEFAULT_CSS = """
    StatItem {
        width: auto;
        height: 2;
        padding: 0 3;
        text-align: center;
    }
    """

    COMPONENT_CLASSES: ClassVar[set[str]] = {"--value"}

    def __init__(self, label: str, help: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self.label = label
        self.value = "-"
        self.tooltip = help

    def set_value(self, value: str) -> None:
        self.value = value
        self.refresh(layout=True)

    def render(self) -> RenderableType:
        value_style = self.get_component_rich_style("--value")
        return Text.assemble(self.label, "\n", (self.value, value_style))


class StatRow(Widget):
    """
    Secondary numbers under the big WPM and accuracy
    """

    DEFAULT_CSS = """
    StatRow {
        layout: horizontal;
        width: 100%;
        height: 2;
        align: center middle;
    }
    """

    def compose(self) -> ComposeResult:
        yield StatItem("raw", "Speed counting every key, right or wrong", id="raw")
        yield StatItem("consistency", "How steady your speed was", id="consistency")
        yield StatItem("time", "How long the test took", id="time")
        yield StatItem("characters", "correct / incorrect / backspaced", id="chars")

    def update_stats(self, stats: StatsTracker) -> None:
        steadiness = consistency(
            [second.raw for second in per_second(stats.checkpoints)]
        )
        counts = char_counts(stats.checkpoints)

        values = {
            "raw": str(stats.raw_wpm),
            "consistency": "-" if steadiness is None else f"{steadiness}%",
            "time": format_duration(stats.elapsed_time),
            "chars": f"{counts.correct}/{counts.incorrect}/{counts.backspaced}",
        }

        for item_id, value in values.items():
            self.query_one(f"#{item_id}", StatItem).set_value(value)
