"""
A thick, three-row font for the big numbers on the result screen
"""

from __future__ import annotations

GLYPHS = {
    "0": ("█▀█", "█ █", "▀▀▀"),
    "1": ("▀█ ", " █ ", "▀▀▀"),
    "2": ("▀▀█", "█▀▀", "▀▀▀"),
    "3": ("▀▀█", " ▀█", "▀▀▀"),
    "4": ("█ █", "▀▀█", "  ▀"),
    "5": ("█▀▀", "▀▀█", "▀▀▀"),
    "6": ("█▀▀", "█▀█", "▀▀▀"),
    "7": ("▀▀█", "  █", "  ▀"),
    "8": ("█▀█", "█▀█", "▀▀▀"),
    "9": ("█▀█", "▀▀█", "▀▀▀"),
}
BLANK = ("   ", "   ", "   ")


def big_digits(text: str) -> list[str]:
    """
    The rows of `text` drawn in the big font, one space between characters
    """

    glyphs = [GLYPHS.get(character, BLANK) for character in text]
    return [" ".join(glyph[row] for glyph in glyphs) for row in range(3)]
