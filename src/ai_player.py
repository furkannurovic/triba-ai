"""The AI player."""

from board import point_index, point_xy
from rules import position_after_moves
from search import best_move

# Experiments use max_nodes, so games repeat exactly; the app uses time_limit (seconds).
DEFAULT_SETTINGS = {"max_nodes": None, "time_limit": 1.0, "max_candidates": 200}


def choose_move(width, height, removed, moves, settings=None):
    """The AI's triangle of (x, y) points, or None if it has no move, and search info.

    moves are the triangles played so far, each three (x, y) points.
    """
    if settings is None:
        settings = DEFAULT_SETTINGS
    point_state, free_side, _ = position_after_moves(width, height, removed, moves)
    played = [tuple(sorted(point_index(x, y, width) for x, y in triangle)) for triangle in moves]
    move, info = best_move(point_state, free_side, width, height, played, settings)
    if move is None:
        return None, info
    return tuple(point_xy(p, width) for p in move), info
