from typing import ClassVar

from rich.console import RenderableType
from rich.text import Text
from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import Label, Static

from smassh.ui.events import SetScreen
from smassh.ui.widgets import Space


def next_test(widget: Widget) -> None:
    """
    Start a test with a new paragraph
    """

    widget.screen.query_one(Space).reset()
    widget.post_message(SetScreen("typing"))


def repeat_test(widget: Widget) -> None:
    """
    Start the same paragraph again
    """

    widget.screen.query_one(Space).restart(force=True)
    widget.post_message(SetScreen("typing"))


class ResultStripItem(Label):
    """
    A strip widget item containg action after typing is finished
    """

    DEFAULT_CSS = """
    ResultStripItem {
        padding: 0 3;
    }
    """

    COMPONENT_CLASSES: ClassVar[set[str]] = {"--key"}

    icon: str
    help: str
    keys: str

    def on_mount(self) -> None:
        self.tooltip = self.help

    def render(self) -> RenderableType:
        key_style = self.get_component_rich_style("--key")
        return Text.assemble(
            f"{self.icon} {self.help.lower()} ", (self.keys, key_style)
        )


class NextTest(ResultStripItem):
    icon = ""
    help = "Next test"
    keys = "tab · enter"

    def on_click(self, _) -> None:
        next_test(self)


class RepeatTest(ResultStripItem):
    icon = ""
    help = "Repeat test"
    keys = "r"

    def on_click(self, _) -> None:
        repeat_test(self)


class ResultStrip(Static):
    """
    Strip widget that contain all the available actions on result screen
    """

    DEFAULT_CSS = """
    ResultStrip {
        layout: horizontal;
        align: center middle;
        height: 1;
    }
    """

    def compose(self) -> ComposeResult:
        yield NextTest()
        yield RepeatTest()
