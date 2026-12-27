from __future__ import annotations

from typing import ClassVar

from rich.console import RenderableType
from rich.text import Text
from textual.widget import Widget

from smassh.src.analysis import Second
from smassh.src.chart import axis_max, error_marks, plot

CHART_ROWS = 8


class WpmGraph(Widget):
    """
    WPM and raw WPM for each second of the test, with marks where errors happened
    """

    DEFAULT_CSS = f"""
    WpmGraph {{
        width: 100%;
        height: {CHART_ROWS + 2};
    }}
    """

    COMPONENT_CLASSES: ClassVar[set[str]] = {"--wpm", "--raw", "--error", "--axis"}

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.seconds: list[Second] = []

    @property
    def has_data(self) -> bool:
        """
        Tests shorter than two seconds have too little to draw
        """

        return len(self.seconds) >= 2

    def show(self, seconds: list[Second]) -> None:
        self.seconds = seconds
        self.display = self.has_data
        self.refresh()

    def render(self) -> RenderableType:
        if not self.has_data:
            return ""

        wpm_style = self.get_component_rich_style("--wpm")
        raw_style = self.get_component_rich_style("--raw")
        error_style = self.get_component_rich_style("--error")
        axis_style = self.get_component_rich_style("--axis")

        y_max = axis_max(max(max(s.wpm, s.raw) for s in self.seconds))
        labels = {
            0: str(y_max),
            (CHART_ROWS - 1) // 2: str(y_max // 2),
            CHART_ROWS - 1: "0",
        }
        gutter = len(str(y_max)) + 2
        width = max(self.content_size.width - gutter, 2)

        grid = plot(
            [[s.wpm for s in self.seconds], [s.raw for s in self.seconds]],
            width=width,
            height=CHART_ROWS,
            y_max=y_max,
        )
        line_styles = (wpm_style, raw_style)

        text = Text(no_wrap=True, overflow="crop")
        text.append(" " * gutter)
        text.append(error_marks([s.errors for s in self.seconds], width), error_style)

        for row_index, row in enumerate(grid):
            label = labels.get(row_index, "")
            tick = "┤" if label else "│"
            text.append("\n")
            text.append(f"{label:>{gutter - 2}} {tick}", axis_style)
            for char, line in row:
                if line is None:  # some fonts draw the blank braille cell
                    text.append(" ")
                else:
                    text.append(char, line_styles[line])

        start, end = "1s", f"{len(self.seconds)}s"
        legend = Text.assemble(
            ("━", wpm_style),
            " wpm   ",
            ("━", raw_style),
            " raw   ",
            ("×", error_style),
            " errors",
        )
        padding = max(width - len(start) - len(end) - legend.cell_len, 2)
        text.append("\n")
        text.append(" " * gutter)
        text.append(start, axis_style)
        text.append(" " * (padding // 2))
        text.append_text(legend)
        text.append(" " * (padding - padding // 2))
        text.append(end, axis_style)

        return text
