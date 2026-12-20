"""Whole games between the AI and the random player, for experiments."""

from board import point_xy
from random_player import MAX_TRIES, random_move
from rules import NO_MOVE, apply_move_in_place, new_position
from search import best_move
from seeds import seed_numba


def play_ai_vs_random(width, height, removed, ai_first, seed, settings):
    """Plays one game. Returns whether the AI won, the moves, and the positions searched per AI move."""
    point_state, free_side = new_position(width, height, removed)
    seed_numba(seed)
    moves = []
    nodes = []
    ai_to_move = ai_first
    while True:
        if ai_to_move:
            move, info = best_move(point_state, free_side, width, height, moves, settings)
            if move is not None and info["depth"] > 0:
                nodes.append(info["nodes"])
        else:
            a, b, c = random_move(point_state, free_side, width, MAX_TRIES)
            move = None if a == NO_MOVE else (int(a), int(b), int(c))
        if move is None:
            return {"ai_won": not ai_to_move, "moves": moves, "nodes": nodes}
        apply_move_in_place(point_state, free_side, width, move[0], move[1], move[2])
        moves.append(move)
        ai_to_move = not ai_to_move


def moves_as_points(moves, width):
    """Moves as lists of [x, y] points, the format the app uses."""
    return [[list(point_xy(p, width)) for p in move] for move in moves]
