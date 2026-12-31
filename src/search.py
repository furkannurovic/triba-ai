"""Negamax search with alpha-beta pruning, iterative deepening and a transposition table.

Moves are triples of point indices. A position's key is the set of moves played.
"""

import random
import time

from candidates import candidate_moves
from evaluation import evaluate_v1
from rules import apply_move_in_place, first_legal_moves
from solver import SOLVER_MOVES, solve

WIN = 1_000_000
MAX_DEPTH = 100
ROOT_SOLVER_MOVES = 200   # the solver picks the AI's own move up to this many legal moves

EXACT = 0
LOWER = 1   # the real value is at least this
UPPER = 2   # the real value is at most this


def new_budget(max_nodes, time_limit):
    deadline = None
    if time_limit is not None:
        deadline = time.perf_counter() + time_limit
    return {"nodes": 0, "max_nodes": max_nodes, "deadline": deadline}


def count_node(budget):
    """Counts one more position. False when the budget is used up."""
    budget["nodes"] += 1
    if budget["max_nodes"] is not None and budget["nodes"] > budget["max_nodes"]:
        return False
    if budget["deadline"] is not None and time.perf_counter() > budget["deadline"]:
        return False
    return True


def play_on_copy(point_state, free_side, width, move):
    point_state = point_state.copy()
    free_side = free_side.copy()
    a, b, c = move
    apply_move_in_place(point_state, free_side, width, a, b, c)
    return point_state, free_side


def exact_value(point_state, free_side, width, limit):
    """WIN or -WIN when the position has at most limit legal moves, otherwise None."""
    moves = first_legal_moves(point_state, free_side, width, limit + 1)
    if len(moves) > limit:
        return None
    won, _ = solve(moves, width)
    return WIN if won else -WIN


def tried_first(moves, first):
    if first in moves:
        return [first] + [move for move in moves if move != first]
    return moves


def negamax(point_state, free_side, key, depth, alpha, beta, search):
    """Value for the player to move, or None when the budget runs out."""
    if not count_node(search["budget"]):
        return None
    width = search["width"]
    height = search["height"]

    value = exact_value(point_state, free_side, width, search["solver_moves"])
    if value is not None:
        return value
    if depth == 0:
        return evaluate_v1(point_state, free_side, width, height)

    first = None
    entry = search["table"].get(key)
    if entry is not None:
        entry_depth, value, flag, first = entry
        if entry_depth >= depth:
            if flag == EXACT or (flag == LOWER and value >= beta) or (flag == UPPER and value <= alpha):
                return value

    moves = candidate_moves(point_state, free_side, width, height, search["max_candidates"])
    if len(moves) == 0:
        return -WIN

    alpha_start = alpha
    best_value = -WIN - 1
    best_move = moves[0]
    for move in tried_first(moves, first):
        child_state, child_side = play_on_copy(point_state, free_side, width, move)
        value = negamax(child_state, child_side, key | {move}, depth - 1, -beta, -alpha, search)
        if value is None:
            return None
        value = -value
        if value > best_value:
            best_value = value
            best_move = move
        alpha = max(alpha, value)
        if alpha >= beta:
            break

    flag = EXACT
    if best_value <= alpha_start:
        flag = UPPER
    elif best_value >= beta:
        flag = LOWER
    search["table"][key] = (depth, best_value, flag, best_move)
    return best_value


def search_root(point_state, free_side, key, moves, depth, search):
    """Best move and its value at this depth, or (None, None) when the budget runs out."""
    best_move = None
    best_value = -WIN - 1
    for move in moves:
        child_state, child_side = play_on_copy(point_state, free_side, search["width"], move)
        value = negamax(child_state, child_side, key | {move}, depth - 1, -WIN - 1, -best_value, search)
        if value is None:
            return None, None
        if -value > best_value:
            best_value = -value
            best_move = move
    return best_move, best_value


def best_move(point_state, free_side, width, height, played, settings):
    """Searches depth 1, 2, 3, ... until the budget runs out or the result is proven.

    With few legal moves the solver decides. If not even depth 1 finishes, the first candidate is played.
    """
    root_solver_moves = settings.get("root_solver_moves", ROOT_SOLVER_MOVES)
    legal = first_legal_moves(point_state, free_side, width, root_solver_moves + 1)
    if len(legal) == 0:
        return None, {"depth": 0, "nodes": 0, "value": -WIN}
    moves = candidate_moves(point_state, free_side, width, height, settings["max_candidates"])
    if settings.get("seed") is not None:
        # with a seed, equally good moves are picked in a random order
        rng = random.Random(f"{settings['seed']}-{len(played)}")
        rng.shuffle(legal)
        rng.shuffle(moves)
    if len(legal) <= root_solver_moves:
        won, move = solve(legal, width)
        if won:
            return move, {"depth": 0, "nodes": 1, "value": WIN}
        return moves[0], {"depth": 0, "nodes": 1, "value": -WIN}
    if len(moves) == 1:
        return moves[0], {"depth": 0, "nodes": 0, "value": 0}

    search = {
        "width": width,
        "height": height,
        "max_candidates": settings["max_candidates"],
        "solver_moves": settings.get("solver_moves", SOLVER_MOVES),
        "table": {},
        "budget": new_budget(settings["max_nodes"], settings["time_limit"]),
    }
    key = frozenset(played)
    choice = moves[0]
    value = 0
    depth_done = 0
    for depth in range(1, MAX_DEPTH + 1):
        move, move_value = search_root(point_state, free_side, key, tried_first(moves, choice), depth, search)
        if move is None:
            break
        choice = move
        value = move_value
        depth_done = depth
        if abs(value) == WIN:
            break
    return choice, {"depth": depth_done, "nodes": search["budget"]["nodes"], "value": value}
