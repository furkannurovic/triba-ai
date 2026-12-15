"""Random player: every legal move is equally likely. Seed it with seeds.seed_numba."""

import numpy as np
from numba import njit

from rules import (NO_MOVE, apply_move_in_place, count_legal_moves, free_point_list,
                   is_legal_move, new_position, nth_legal_move)
from seeds import seed_numba

MAX_TRIES = 200


@njit(cache=True)
def sort3(a, b, c):
    if a > b:
        a, b = b, a
    if b > c:
        b, c = c, b
    if a > b:
        a, b = b, a
    return a, b, c


@njit(cache=True)
def random_move(point_state, free_side, width, max_tries):
    free = free_point_list(point_state)
    n = len(free)
    if n >= 3:
        # Random triples hit every legal triangle with the same chance.
        for _ in range(max_tries):
            i = np.random.randint(0, n)
            j = np.random.randint(0, n)
            k = np.random.randint(0, n)
            if i == j or j == k or i == k:
                continue
            if is_legal_move(point_state, free_side, width, free[i], free[j], free[k]):
                return sort3(free[i], free[j], free[k])

    count = count_legal_moves(point_state, free_side, width)
    if count == 0:
        return NO_MOVE, NO_MOVE, NO_MOVE
    return nth_legal_move(point_state, free_side, width, np.random.randint(0, count))


def play_random_game(width, height, removed, seed):
    point_state, free_side = new_position(width, height, removed)
    seed_numba(seed)
    moves = []
    while True:
        a, b, c = random_move(point_state, free_side, width, MAX_TRIES)
        if a == NO_MOVE:
            return moves
        apply_move_in_place(point_state, free_side, width, a, b, c)
        moves.append((int(a), int(b), int(c)))
