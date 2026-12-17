"""Position evaluation, used when the search stops before the end of the game."""

import numpy as np
from numba import njit

from rules import is_legal_move

EVAL_SCORE = 1


@njit(cache=True)
def small_triangle_count(point_state, free_side, width, height):
    """Greedy count of small triangles, each in its own 2 × 2 block of points.

    Blocks with no common point never touch, so all counted triangles could be played.
    """
    taken = np.zeros(len(point_state), dtype=np.uint8)
    count = 0
    for y in range(height - 1):
        for x in range(width - 1):
            a = y * width + x
            b = a + 1
            c = a + width
            d = c + 1
            if taken[a] == 1 or taken[b] == 1 or taken[c] == 1 or taken[d] == 1:
                continue
            if (is_legal_move(point_state, free_side, width, a, b, c)
                    or is_legal_move(point_state, free_side, width, a, b, d)
                    or is_legal_move(point_state, free_side, width, a, c, d)
                    or is_legal_move(point_state, free_side, width, b, c, d)):
                taken[a] = 1
                taken[b] = 1
                taken[c] = 1
                taken[d] = 1
                count += 1
    return count


@njit(cache=True)
def evaluate_v1(point_state, free_side, width, height):
    """Good for the player to move when the count of small triangles is odd."""
    if small_triangle_count(point_state, free_side, width, height) % 2 == 1:
        return EVAL_SCORE
    return -EVAL_SCORE
