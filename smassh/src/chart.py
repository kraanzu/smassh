"""
Line charts drawn with braille characters: each cell holds a 2 x 4 grid of dots
"""

from __future__ import annotations

import math
from typing import Optional

BRAILLE_BASE = 0x2800
ERROR_MARK = "×"

# dot bit for (column, row) inside one braille cell
DOT_BITS = (
    (0x01, 0x02, 0x04, 0x40),
    (0x08, 0x10, 0x20, 0x80),
)

Cell = tuple[str, Optional[int]]  # character, index of the line that owns it


def _round(value: float) -> int:
    return math.floor(value + 0.5)


def _x_pixel(index: int, count: int, pixels: int) -> int:
    """
    Where point `index` of `count` lands across `pixels` dot columns
    """

    if count <= 1:
        return 0
    return _round(index * (pixels - 1) / (count - 1))


def _line_dots(points: list[tuple[int, int]]) -> set[tuple[int, int]]:
    """
    Dots on the straight segments joining consecutive points
    """

    dots = set(points[:1])

    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for step in range(steps + 1):
            t = step / steps
            dots.add((_round(x0 + (x1 - x0) * t), _round(y0 + (y1 - y0) * t)))

    return dots


def plot(
    lines: list[list[float]], width: int, height: int, y_max: float
) -> list[list[Cell]]:
    """
    Draw each line, scaled from 0 to `y_max`, into a `width` x `height` grid of cells.
    A cell belongs to the first line that has a dot in it.
    """

    x_pixels, y_pixels = width * 2, height * 4
    masks = [[0] * width for _ in range(height)]
    owner: list[list[int | None]] = [[None] * width for _ in range(height)]

    for line_index, values in enumerate(lines):
        points = []
        for index, value in enumerate(values):
            level = min(max(value / y_max, 0), 1) if y_max else 0
            y = (y_pixels - 1) - _round(level * (y_pixels - 1))
            points.append((_x_pixel(index, len(values), x_pixels), y))

        for x, y in _line_dots(points):
            row, column = y // 4, x // 2
            masks[row][column] |= DOT_BITS[x % 2][y % 4]
            if owner[row][column] is None:
                owner[row][column] = line_index

    return [
        [(chr(BRAILLE_BASE + mask), line) for mask, line in zip(mask_row, owner_row)]
        for mask_row, owner_row in zip(masks, owner)
    ]


def axis_max(peak: float) -> int:
    """
    Top of the y axis: the peak rounded up to a multiple of ten
    """

    return max(10, math.ceil(peak / 10) * 10)


def error_marks(errors: list[int], width: int) -> str:
    """
    A row with a mark above every cell where a second had errors
    """

    row = [" "] * width
    for index, count in enumerate(errors):
        if count:
            row[_x_pixel(index, len(errors), width * 2) // 2] = ERROR_MARK

    return "".join(row)


SPARK_BARS = "▁▂▃▄▅▆▇█"


def sparkline(values: list[float]) -> str:
    """
    One bar per value, scaled from zero to the highest value
    """

    peak = max(values, default=0)
    if peak <= 0:
        return SPARK_BARS[0] * len(values)

    levels = len(SPARK_BARS)
    return "".join(
        SPARK_BARS[max(math.ceil(value / peak * levels) - 1, 0)] for value in values
    )
