from __future__ import annotations

from typing import ClassVar

from rich.console import RenderableType
from rich.text import Text
from textual.widget import Widget

from smassh.src.parser import settings


def describe_test() -> str:
    """
    The test settings, e.g. "words 25 · english · expert · punctuation"
    """

    mode = settings.get("mode")
    parts = [f"{mode} {settings.get(f'{mode}_count')}", settings.get("language")]

    if (difficulty := settings.get("difficulty")) != "normal":
        parts.append(difficulty)
    if settings.get("punctuations"):
        parts.append("punctuation")
    if settings.get("numbers"):
        parts.append("numbers")

    return " · ".join(parts)


class ResultHeader(Widget):
    """
    Line above the results naming the test, with a badge when the test failed
    """

    DEFAULT_CSS = """
    ResultHeader {
        height: 1;
        width: 100%;
        content-align: center middle;
    }
    """

    COMPONENT_CLASSES: ClassVar[set[str]] = {"--failed-badge", "--failed-reason"}

    description = ""
    reason: str | None = None

    def show(self, failed: bool, reason: str | None) -> None:
        self.description = describe_test()
        self.reason = (reason or "test failed") if failed else None
        self.refresh()

    def render(self) -> RenderableType:
        text = Text(self.description)

        if self.reason is not None:
            text.append("   ")
            text.append(" FAILED ", self.get_component_rich_style("--failed-badge"))
            text.append(
                f" {self.reason}", self.get_component_rich_style("--failed-reason")
            )

        return text
