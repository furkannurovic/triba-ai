"""Opponents for experiment 5.2."""

from candidates import candidate_moves
from random_player import MAX_TRIES, random_move
from rules import NO_MOVE, count_legal_moves, first_legal_moves
from search import best_move, play_on_copy
from solver import SOLVER_MOVES, winning_moves

OPPONENTS = ["random", "greedy", "trap", "strong"]
GREEDY_CANDIDATES = 200
STRONG_FACTOR = 4   # the strong opponent searches this many times more positions than the AI


def random_opponent_move(point_state, free_side, width):
    a, b, c = random_move(point_state, free_side, width, MAX_TRIES)
    if a == NO_MOVE:
        return None
    return (int(a), int(b), int(c))


def greedy_move(point_state, free_side, width, height):
    """The candidate move that leaves the other player the fewest legal moves."""
    best = None
    fewest = 0
    for move in candidate_moves(point_state, free_side, width, height, GREEDY_CANDIDATES):
        after_state, after_side = play_on_copy(point_state, free_side, width, move)
        left = count_legal_moves(after_state, after_side, width)
        if best is None or left < fewest:
            best = move
            fewest = left
    return best


def trap_move(point_state, free_side, width, height):
    """Wins with the solver when it can. When it is lost, it leaves the other player
    as few winning replies as possible. In big positions it plays like greedy."""
    legal = first_legal_moves(point_state, free_side, width, SOLVER_MOVES + 1)
    if len(legal) > SOLVER_MOVES:
        return greedy_move(point_state, free_side, width, height)
    if len(legal) == 0:
        return None
    winning = winning_moves(legal, width)
    if winning:
        return winning[0]
    best = None
    fewest = 0
    for move in legal:
        after_state, after_side = play_on_copy(point_state, free_side, width, move)
        replies = first_legal_moves(after_state, after_side, width, SOLVER_MOVES + 1)
        count = len(winning_moves(replies, width))
        if best is None or count < fewest:
            best = move
            fewest = count
    return best


def opponent_move(kind, point_state, free_side, width, height, played, settings):
    """A move for the opponent named kind, or None if it has no move."""
    if kind == "random":
        return random_opponent_move(point_state, free_side, width)
    if kind == "greedy":
        return greedy_move(point_state, free_side, width, height)
    if kind == "trap":
        return trap_move(point_state, free_side, width, height)
    strong = {**settings, "max_nodes": settings["max_nodes"] * STRONG_FACTOR}
    return best_move(point_state, free_side, width, height, played, strong)[0]
