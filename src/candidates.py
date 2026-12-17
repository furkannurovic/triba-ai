"""The moves the search looks at."""

import numpy as np
from numba import njit

from board import FREE
from rules import cross_xy, first_legal_moves, free_point_list, is_legal_move

SMALL_BOX = 2   # a small triangle fits in a box of 3 × 3 points


@njit(cache=True)
def twice_area(width, a, b, c):
    return abs(cross_xy(a % width, a // width, b % width, b // width, c % width, c // width))


@njit(cache=True)
def small_triangles(point_state, free_side, width, height):
    moves = []
    near = np.empty((SMALL_BOX + 1) * (2 * SMALL_BOX + 1), dtype=np.int64)
    for a in free_point_list(point_state):
        ax, ay = a % width, a // width
        count = 0
        for y in range(ay, min(ay + SMALL_BOX, height - 1) + 1):
            for x in range(max(0, ax - SMALL_BOX), min(ax + SMALL_BOX, width - 1) + 1):
                p = y * width + x
                if p > a and point_state[p] == FREE:
                    near[count] = p
                    count += 1
        for i in range(count):
            for j in range(i + 1, count):
                b = near[i]
                c = near[j]
                xs_spread = max(ax, b % width, c % width) - min(ax, b % width, c % width)
                if xs_spread <= SMALL_BOX and is_legal_move(point_state, free_side, width, a, b, c):
                    moves.append((a, b, c))
    return moves


@njit(cache=True)
def smallest_first(moves, width):
    sizes = np.empty(len(moves), dtype=np.int64)
    for i in range(len(moves)):
        a, b, c = moves[i]
        sizes[i] = twice_area(width, a, b, c)
    order = np.argsort(sizes, kind="mergesort")
    return [moves[i] for i in order]


@njit(cache=True)
def candidate_moves(point_state, free_side, width, height, max_count):
    """All legal moves when there are few, otherwise the small triangles. Smallest first."""
    moves = first_legal_moves(point_state, free_side, width, max_count + 1)
    if len(moves) > max_count:
        small = small_triangles(point_state, free_side, width, height)
        if len(small) > 0:
            moves = small
    return smallest_first(moves, width)[:max_count]
