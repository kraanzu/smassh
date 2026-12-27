from __future__ import annotations

from textual.message import Message

from smassh.src import StatsTracker


class SetScreen(Message):
    """
    Emitted to change the screen content
    """

    def __init__(self, screen_name: str) -> None:
        super().__init__()
        self.screen_name = screen_name


class ShowResults(Message):
    """
    Emitted when the typing is finished
    """

    def __init__(
        self,
        stats: StatsTracker,
        paragraph: str,
        failed: bool = False,
        reason: str | None = None,
    ) -> None:
        super().__init__()
        self.stats = stats
        self.paragraph = paragraph  # the text the test asked for
        self.failed = failed
        self.reason = reason  # why the test failed, if it did
