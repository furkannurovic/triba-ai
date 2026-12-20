"""The moves the search looks at."""

import numpy as np
from numba import njit

from board import FREE
from rules import cross_xy, first_legal_moves, free_point_list, gcd, is_legal_move

SMALL_BOX = 2   # a small triangle fits in a box of 3 × 3 points
SPLIT_BOX = 4   # a triangle that closes off points fits in a box of 5 × 5 points
MIN_INSIDE = 3
MAX_INSIDE = 10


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
def grid_points_inside(width, a, b, c):
    """Grid points strictly inside the triangle, by Pick's theorem: area = inside + boundary / 2 - 1."""
    ax, ay = a % width, a // width
    bx, by = b % width, b // width
    cx, cy = c % width, c // width
    boundary = gcd(abs(bx - ax), abs(by - ay)) + gcd(abs(cx - bx), abs(cy - by)) + gcd(abs(ax - cx), abs(ay - cy))
    return (twice_area(width, a, b, c) - boundary + 2) // 2


@njit(cache=True)
def free_points_inside(point_state, width, a, b, c):
    ax, ay = a % width, a // width
    bx, by = b % width, b // width
    cx, cy = c % width, c // width
    count = 0
    for y in range(min(ay, by, cy), max(ay, by, cy) + 1):
        for x in range(min(ax, bx, cx), max(ax, bx, cx) + 1):
            if point_state[y * width + x] != FREE:
                continue
            d1 = cross_xy(ax, ay, bx, by, x, y)
            d2 = cross_xy(bx, by, cx, cy, x, y)
            d3 = cross_xy(cx, cy, ax, ay, x, y)
            if (d1 > 0 and d2 > 0 and d3 > 0) or (d1 < 0 and d2 < 0 and d3 < 0):
                count += 1
    return count


@njit(cache=True)
def splitting_triangles(point_state, free_side, width, height):
    """Legal triangles that close off MIN_INSIDE to MAX_INSIDE free points."""
    moves = []
    near = np.empty((SPLIT_BOX + 1) * (2 * SPLIT_BOX + 1), dtype=np.int64)
    for a in free_point_list(point_state):
        ax, ay = a % width, a // width
        count = 0
        for y in range(ay, min(ay + SPLIT_BOX, height - 1) + 1):
            for x in range(max(0, ax - SPLIT_BOX), min(ax + SPLIT_BOX, width - 1) + 1):
                p = y * width + x
                if p > a and point_state[p] == FREE:
                    near[count] = p
                    count += 1
        for i in range(count):
            for j in range(i + 1, count):
                b = near[i]
                c = near[j]
                xs_spread = max(ax, b % width, c % width) - min(ax, b % width, c % width)
                if xs_spread > SPLIT_BOX or grid_points_inside(width, a, b, c) < MIN_INSIDE:
                    continue
                if not is_legal_move(point_state, free_side, width, a, b, c):
                    continue
                inside = free_points_inside(point_state, width, a, b, c)
                if MIN_INSIDE <= inside <= MAX_INSIDE:
                    moves.append((a, b, c))
    return moves


@njit(cache=True)
def candidate_moves(point_state, free_side, width, height, max_count):
    """All legal moves when there are few, smallest first.

    Otherwise small triangles first, then triangles that close off a few points (at most half).
    """
    moves = first_legal_moves(point_state, free_side, width, max_count + 1)
    if len(moves) <= max_count:
        return smallest_first(moves, width)
    split = splitting_triangles(point_state, free_side, width, height)[:max_count // 2]
    small = smallest_first(small_triangles(point_state, free_side, width, height), width)[:max_count - len(split)]
    if len(small) + len(split) == 0:
        return moves[:max_count]
    return small + split
