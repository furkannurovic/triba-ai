"""Triba rules, fast, in Numba. Same answers as reference_rules.py.

free_side[p, q] is 1 while a side from point p to point q is still allowed.
It is kept up to date only between free points, the only ones that can be vertices.
"""

import numpy as np
from numba import njit

from board import BLOCKED, FREE, new_point_state, point_index

NO_MOVE = -1


def new_position(width, height, removed):
    point_state = new_point_state(width, height, removed)
    n = width * height
    free_side = np.ones((n, n), dtype=np.uint8)
    np.fill_diagonal(free_side, 0)
    return point_state, free_side


def position_after_moves(width, height, removed, moves):
    """Plays the moves. bad_move is the number of the first illegal move, or 0."""
    point_state, free_side = new_position(width, height, removed)
    for number, triangle in enumerate(moves, start=1):
        a, b, c = [point_index(x, y, width) for x, y in triangle]
        if not is_legal_move(point_state, free_side, width, a, b, c):
            return point_state, free_side, number
        apply_move_in_place(point_state, free_side, width, a, b, c)
    return point_state, free_side, 0


@njit(cache=True)
def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a


@njit(cache=True)
def cross_xy(ox, oy, ax, ay, bx, by):
    return (ax - ox) * (by - oy) - (ay - oy) * (bx - ox)


@njit(cache=True)
def on_segment_xy(px, py, ax, ay, bx, by):
    if cross_xy(ax, ay, bx, by, px, py) != 0:
        return False
    return min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by)


@njit(cache=True)
def segments_touch(width, a, b, c, d):
    ax, ay = a % width, a // width
    bx, by = b % width, b // width
    cx, cy = c % width, c // width
    dx, dy = d % width, d // width
    d1 = cross_xy(cx, cy, dx, dy, ax, ay)
    d2 = cross_xy(cx, cy, dx, dy, bx, by)
    d3 = cross_xy(ax, ay, bx, by, cx, cy)
    d4 = cross_xy(ax, ay, bx, by, dx, dy)
    ab_splits_cd = (d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)
    cd_splits_ab = (d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)
    if ab_splits_cd and cd_splits_ab:
        return True
    return (on_segment_xy(ax, ay, cx, cy, dx, dy) or on_segment_xy(bx, by, cx, cy, dx, dy)
            or on_segment_xy(cx, cy, ax, ay, bx, by) or on_segment_xy(dx, dy, ax, ay, bx, by))


@njit(cache=True)
def touches_triangle(width, p, q, a, b, c):
    return segments_touch(width, p, q, a, b) or segments_touch(width, p, q, b, c) or segments_touch(width, p, q, c, a)


@njit(cache=True)
def is_on_one_line(width, a, b, c):
    return cross_xy(a % width, a // width, b % width, b // width, c % width, c // width) == 0


@njit(cache=True)
def free_point_list(point_state):
    count = 0
    for p in range(len(point_state)):
        if point_state[p] == FREE:
            count += 1
    points = np.empty(count, dtype=np.int64)
    k = 0
    for p in range(len(point_state)):
        if point_state[p] == FREE:
            points[k] = p
            k += 1
    return points


@njit(cache=True)
def is_legal_move(point_state, free_side, width, a, b, c):
    if a == b or b == c or a == c:
        return False
    if point_state[a] != FREE or point_state[b] != FREE or point_state[c] != FREE:
        return False
    if free_side[a, b] == 0 or free_side[b, c] == 0 or free_side[a, c] == 0:
        return False
    return not is_on_one_line(width, a, b, c)


@njit(cache=True)
def block_side_points(point_state, width, p, q):
    px, py = p % width, p // width
    qx, qy = q % width, q // width
    steps = gcd(abs(qx - px), abs(qy - py))
    step_x = (qx - px) // steps
    step_y = (qy - py) // steps
    for i in range(steps + 1):
        k = (py + i * step_y) * width + (px + i * step_x)
        if point_state[k] == FREE:
            point_state[k] = BLOCKED


@njit(cache=True)
def apply_move_in_place(point_state, free_side, width, a, b, c):
    """Draws a legal move."""
    block_side_points(point_state, width, a, b)
    block_side_points(point_state, width, b, c)
    block_side_points(point_state, width, c, a)

    min_x = min(a % width, b % width, c % width)
    max_x = max(a % width, b % width, c % width)
    min_y = min(a // width, b // width, c // width)
    max_y = max(a // width, b // width, c // width)
    free = free_point_list(point_state)
    for i in range(len(free)):
        p = free[i]
        px, py = p % width, p // width
        for j in range(i + 1, len(free)):
            q = free[j]
            if free_side[p, q] == 0:
                continue
            qx, qy = q % width, q // width
            # A side outside the triangle's bounding box cannot touch it.
            if max(px, qx) < min_x or min(px, qx) > max_x or max(py, qy) < min_y or min(py, qy) > max_y:
                continue
            if touches_triangle(width, p, q, a, b, c):
                free_side[p, q] = 0
                free_side[q, p] = 0


@njit(cache=True)
def count_legal_moves(point_state, free_side, width):
    free = free_point_list(point_state)
    count = 0
    for i in range(len(free)):
        for j in range(i + 1, len(free)):
            if free_side[free[i], free[j]] == 0:
                continue
            for k in range(j + 1, len(free)):
                if is_legal_move(point_state, free_side, width, free[i], free[j], free[k]):
                    count += 1
    return count


@njit(cache=True)
def nth_legal_move(point_state, free_side, width, n):
    """Legal move number n, in the order count_legal_moves counts them."""
    free = free_point_list(point_state)
    count = 0
    for i in range(len(free)):
        for j in range(i + 1, len(free)):
            if free_side[free[i], free[j]] == 0:
                continue
            for k in range(j + 1, len(free)):
                if is_legal_move(point_state, free_side, width, free[i], free[j], free[k]):
                    if count == n:
                        return free[i], free[j], free[k]
                    count += 1
    return NO_MOVE, NO_MOVE, NO_MOVE


@njit(cache=True)
def list_legal_moves(point_state, free_side, width):
    moves = np.empty((count_legal_moves(point_state, free_side, width), 3), dtype=np.int64)
    free = free_point_list(point_state)
    n = 0
    for i in range(len(free)):
        for j in range(i + 1, len(free)):
            if free_side[free[i], free[j]] == 0:
                continue
            for k in range(j + 1, len(free)):
                if is_legal_move(point_state, free_side, width, free[i], free[j], free[k]):
                    moves[n, 0] = free[i]
                    moves[n, 1] = free[j]
                    moves[n, 2] = free[k]
                    n += 1
    return moves


@njit(cache=True)
def first_legal_moves(point_state, free_side, width, limit):
    """At most limit legal moves, in the order count_legal_moves counts them."""
    moves = []
    free = free_point_list(point_state)
    for i in range(len(free)):
        for j in range(i + 1, len(free)):
            if free_side[free[i], free[j]] == 0:
                continue
            for k in range(j + 1, len(free)):
                if is_legal_move(point_state, free_side, width, free[i], free[j], free[k]):
                    moves.append((free[i], free[j], free[k]))
                    if len(moves) == limit:
                        return moves
    return moves


@njit(cache=True)
def has_legal_move(point_state, free_side, width):
    return len(first_legal_moves(point_state, free_side, width, 1)) > 0
