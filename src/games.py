"""Whole games between the AI and other players, for experiments."""

from board import point_xy
from opponents import opponent_move, random_opponent_move
from random_player import MAX_TRIES, random_move
from rules import NO_MOVE, apply_move_in_place, new_position
from search import best_move
from seeds import seed_numba

OPENING_MOVES = 2   # the opponent's first moves are random, so games against fixed opponents differ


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


def play_ai_first(width, height, removed, opponent, seed, settings):
    """The AI plays first against an opponent from opponents.py. Returns whether the AI won and the moves."""
    point_state, free_side = new_position(width, height, removed)
    seed_numba(seed)
    moves = []
    while True:
        ai_to_move = len(moves) % 2 == 0
        if ai_to_move:
            move, _ = best_move(point_state, free_side, width, height, moves, settings)
        elif len(moves) < 2 * OPENING_MOVES:
            move = random_opponent_move(point_state, free_side, width)
        else:
            move = opponent_move(opponent, point_state, free_side, width, height, moves, settings)
        if move is None:
            return {"ai_won": not ai_to_move, "moves": moves}
        apply_move_in_place(point_state, free_side, width, move[0], move[1], move[2])
        moves.append(move)


def moves_as_points(moves, width):
    """Moves as lists of [x, y] points, the format the app uses."""
    return [[list(point_xy(p, width)) for p in move] for move in moves]
