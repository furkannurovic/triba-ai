"""Exact solver for positions with few legal moves.

From any position, a move takes away itself and every legal move whose sides touch it;
nothing else changes. Groups of moves that do not touch, directly or through other moves,
are separate games, and their Grundy values combine by XOR. A position is won for the
player to move exactly when its Grundy value is not zero.
"""

import numpy as np
from numba import njit

from rules import segments_touch

SOLVER_MOVES = 60   # positions with at most this many legal moves are solved exactly

# (swap x and y, mirror x, mirror y): the 8 ways to turn or mirror the grid
SYMMETRIES = [(swap, flip_x, flip_y) for swap in (False, True) for flip_x in (False, True) for flip_y in (False, True)]

# Grundy values by shape, kept for the whole run; they never change.
shape_values = {}


@njit(cache=True)
def triangles_touch(width, m, n):
    for i in range(3):
        for j in range(3):
            if segments_touch(width, m[i], m[(i + 1) % 3], n[j], n[(j + 1) % 3]):
                return True
    return False


@njit(cache=True)
def touch_matrix(moves, width):
    count = len(moves)
    touch = np.zeros((count, count), dtype=np.uint8)
    for i in range(count):
        touch[i, i] = 1
        for j in range(i + 1, count):
            if triangles_touch(width, moves[i], moves[j]):
                touch[i, j] = 1
                touch[j, i] = 1
    return touch


def separate_games(group, touching):
    """Splits a set of moves into groups that do not touch each other."""
    games = []
    left = set(group)
    while left:
        start = left.pop()
        game = {start}
        stack = [start]
        while stack:
            move = stack.pop()
            for other in touching[move]:
                if other in left:
                    left.remove(other)
                    game.add(other)
                    stack.append(other)
        games.append(frozenset(game))
    return games


def shape_key(group, points):
    """The same key for groups of moves that are equal after shifting, turning or mirroring."""
    best = None
    for swap, flip_x, flip_y in SYMMETRIES:
        triangles = []
        for move in group:
            triangle = []
            for x, y in points[move]:
                if swap:
                    x, y = y, x
                if flip_x:
                    x = -x
                if flip_y:
                    y = -y
                triangle.append((x, y))
            triangles.append(sorted(triangle))
        min_x = min(x for triangle in triangles for x, y in triangle)
        min_y = min(y for triangle in triangles for x, y in triangle)
        key = tuple(sorted(tuple((x - min_x, y - min_y) for x, y in triangle) for triangle in triangles))
        if best is None or key < best:
            best = key
    return best


def grundy(group, touching, points, seen):
    if group in seen:
        return seen[group]
    key = shape_key(group, points)
    if key not in shape_values:
        reachable = set()
        for move in group:
            value = 0
            for game in separate_games(group - touching[move], touching):
                value ^= grundy(game, touching, points, seen)
            reachable.add(value)
        value = 0
        while value in reachable:
            value += 1
        shape_values[key] = value
    seen[group] = shape_values[key]
    return seen[group]


def prepare(moves, width):
    """For each move, the set of moves it takes away, and its points as (x, y)."""
    touch = touch_matrix(np.array(moves, dtype=np.int64), width)
    touching = [frozenset(np.flatnonzero(row).tolist()) for row in touch]
    points = [[(p % width, p // width) for p in move] for move in moves]
    return touching, points


def value_after(move, touching, points, seen):
    """Grundy value of what is left after move (an index into the move list)."""
    value = 0
    rest = frozenset(range(len(touching))) - touching[move]
    for game in separate_games(rest, touching):
        value ^= grundy(game, touching, points, seen)
    return value


def solve(moves, width):
    """Returns (won, winning_move) for the player to move. moves are all legal moves."""
    if len(moves) == 0:
        return False, None
    touching, points = prepare(moves, width)
    seen = {}
    for i in range(len(moves)):
        if value_after(i, touching, points, seen) == 0:
            return True, moves[i]
    return False, None


def winning_moves(moves, width):
    """Every move after which the opponent is lost. moves are all legal moves."""
    if len(moves) == 0:
        return []
    touching, points = prepare(moves, width)
    seen = {}
    return [moves[i] for i in range(len(moves)) if value_after(i, touching, points, seen) == 0]
