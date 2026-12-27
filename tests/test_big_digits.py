from smassh.src.big_digits import big_digits


def test_digits_are_drawn_three_rows_tall_with_a_gap_between_them():
    assert big_digits("51") == [
        "█▀▀ ▀█ ",
        "▀▀█  █ ",
        "▀▀▀ ▀▀▀",
    ]


def test_every_digit_has_a_glyph():
    rows = big_digits("0123456789")

    assert len(rows) == 3
    assert all(len(row) == 10 * 4 - 1 for row in rows)


def test_characters_without_a_glyph_are_left_blank():
    assert big_digits("-") == ["   ", "   ", "   "]
