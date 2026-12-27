from smassh.src.chart import axis_max, error_marks, plot, sparkline, x_labels


def chars(grid) -> list[str]:
    return ["".join(char for char, _ in row) for row in grid]


def owners(grid) -> list[list]:
    return [[owner for _, owner in row] for row in grid]


def test_a_line_at_the_maximum_sits_on_the_top_dots():
    assert chars(plot([[10, 10]], width=1, height=1, y_max=10)) == ["⠉"]


def test_a_line_at_zero_sits_on_the_bottom_dots():
    assert chars(plot([[0, 0]], width=1, height=1, y_max=10)) == ["⣀"]


def test_points_are_joined_by_a_continuous_line():
    # from bottom-left to top-right: every dot row of the cell is touched once
    assert chars(plot([[0, 10]], width=1, height=1, y_max=10)) == ["⡜"]


def test_a_line_spans_several_cells():
    grid = plot([[10, 10, 0, 0]], width=2, height=2, y_max=10)

    # top cell row: flat at the top, then the drop starts down the right edge
    assert chars(grid) == ["⢹⠀", "⠀⣇"]


def test_cells_belong_to_the_first_line_drawn_in_them():
    grid = plot([[10, 10], [0, 0]], width=1, height=2, y_max=10)

    assert owners(grid) == [[0], [1]]
    assert owners(plot([[10, 10], [10, 10]], width=1, height=1, y_max=10)) == [[0]]


def test_empty_cells_belong_to_no_line():
    assert owners(plot([[10, 10]], width=1, height=2, y_max=10)) == [[0], [None]]


def test_a_single_point_is_still_drawn():
    assert chars(plot([[10]], width=1, height=1, y_max=10)) == ["⠁"]


def test_axis_max_rounds_the_peak_up_to_a_multiple_of_ten():
    assert axis_max(57) == 60
    assert axis_max(60) == 60
    assert axis_max(0) == 10


def test_error_marks_line_up_with_the_seconds_they_happened_in():
    # 3 seconds across 3 cells: errors in the first and last second
    assert error_marks([1, 0, 2], width=3) == "× ×"


def test_sparkline_scales_bars_from_zero_to_the_highest_value():
    assert sparkline([0, 25, 50, 100]) == "▁▂▄█"


def test_sparkline_of_nothing_is_empty():
    assert sparkline([]) == ""
    assert sparkline([0, 0]) == "▁▁"


def test_x_labels_mark_each_second_when_there_is_room():
    assert x_labels(3, width=20) == "1s        2s      3s"


def test_x_labels_space_out_and_never_crowd_the_last_label():
    # every 10s fits; 20s would run into 30s so it is left out
    assert x_labels(30, width=20) == "1s    10s        30s"
