"""The board: one state per grid point, point index = y * width + x."""

import numpy as np

FREE = 0
BLOCKED = 1   # on a side of a drawn triangle
REMOVED = 2   # taken out of a special board

MIN_SIZE = 2
MAX_SIZE = 20


def point_index(x, y, width):
    return y * width + x


def point_xy(index, width):
    return index % width, index // width


def board_spec_error(width, height, removed):
    """None if the board is fine, otherwise the reason."""
    if width < MIN_SIZE or height < MIN_SIZE:
        return "Tabla mora imati bar 2 × 2 tačke."
    if width > MAX_SIZE or height > MAX_SIZE:
        return "Tabla može imati najviše 20 × 20 tačaka."
    seen = set()
    for x, y in removed:
        if x < 0 or x >= width or y < 0 or y >= height:
            return "Izbačena tačka je van table."
        if (x, y) in seen:
            return "Ista tačka je izbačena dva puta."
        seen.add((x, y))
    return None


def new_point_state(width, height, removed):
    point_state = np.zeros(width * height, dtype=np.uint8)
    for x, y in removed:
        point_state[point_index(x, y, width)] = REMOVED
    return point_state
