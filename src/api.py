"""Answers to the page. The page keeps the game and sends the whole move list every time."""

import math

import numpy as np

from ai_player import DEFAULT_SETTINGS, choose_move
from board import BLOCKED, board_spec_error, point_xy
from reference_rules import move_error
from rules import has_legal_move, position_after_moves

MIN_AI_TIME = 0.1
MAX_AI_TIME = 5.0


def read_point(value):
    if not isinstance(value, list) or len(value) != 2:
        return None
    x, y = value
    if type(x) is not int or type(y) is not int:
        return None
    return (x, y)


def read_triangle(value):
    if not isinstance(value, list) or len(value) != 3:
        return None
    points = [read_point(p) for p in value]
    if None in points:
        return None
    return tuple(points)


def read_list(value, read_item):
    if not isinstance(value, list):
        return None
    items = [read_item(item) for item in value]
    if None in items:
        return None
    return items


def read_game(data):
    """Returns (game, None) or (None, reason)."""
    if not isinstance(data, dict):
        return None, "Zahtjev nije ispravan."
    width = data.get("width")
    height = data.get("height")
    if type(width) is not int or type(height) is not int:
        return None, "Dimenzije table moraju biti cijeli brojevi."
    removed = read_list(data.get("removed", []), read_point)
    if removed is None:
        return None, "Izbačene tačke nisu ispravno zadate."
    reason = board_spec_error(width, height, removed)
    if reason:
        return None, reason
    moves = read_list(data.get("moves", []), read_triangle)
    if moves is None:
        return None, "Potezi nisu ispravno zadati."
    return {"width": width, "height": height, "removed": removed, "moves": moves}, None


def game_state(game):
    """Everything the page needs to draw the game, or None if a move in the list is illegal."""
    width = game["width"]
    point_state, free_side, bad_move = position_after_moves(width, game["height"], game["removed"], game["moves"])
    if bad_move:
        return None
    to_move = 1 if len(game["moves"]) % 2 == 0 else 2
    game_over = not has_legal_move(point_state, free_side, width)
    blocked = [list(point_xy(int(p), width)) for p in np.flatnonzero(point_state == BLOCKED)]
    triangles = [{"points": [list(p) for p in triangle], "player": 1 if i % 2 == 0 else 2}
                 for i, triangle in enumerate(game["moves"])]
    return {
        "ok": True,
        "triangles": triangles,
        "blocked": blocked,
        "removed": [list(p) for p in game["removed"]],
        "to_move": to_move,
        "game_over": game_over,
        "winner": 3 - to_move if game_over else None,
    }


def answer_state_request(data):
    game, reason = read_game(data)
    if reason:
        return {"ok": False, "reason": reason}
    state = game_state(game)
    if state is None:
        return {"ok": False, "reason": "Lista poteza sadrži nedozvoljen potez."}
    return state


def answer_move_request(data):
    """Is the proposed triangle legal? If it is, the new state; if not, the reason."""
    game, reason = read_game(data)
    if reason:
        return {"ok": False, "reason": reason}
    triangle = read_triangle(data.get("triangle"))
    if triangle is None:
        return {"ok": False, "reason": "Potez mora imati tri tačke."}
    reason = move_error(triangle, game["width"], game["height"], set(game["removed"]), game["moves"])
    if reason:
        return {"ok": False, "reason": reason}
    game["moves"].append(triangle)
    state = game_state(game)
    if state is None:
        return {"ok": False, "reason": "Lista poteza sadrži nedozvoljen potez."}
    return {"ok": True, "state": state}


def read_time_limit(value):
    """Seconds per AI move, kept between MIN_AI_TIME and MAX_AI_TIME, or None if not a number."""
    if value is None:
        return DEFAULT_SETTINGS["time_limit"]
    if type(value) not in (int, float) or not math.isfinite(value):
        return None
    return min(max(value, MIN_AI_TIME), MAX_AI_TIME)


def answer_ai_move_request(data):
    """The computer's move and the new state, or the reason it cannot play."""
    game, reason = read_game(data)
    if reason:
        return {"ok": False, "reason": reason}
    time_limit = read_time_limit(data.get("time_limit"))
    if time_limit is None:
        return {"ok": False, "reason": "Vrijeme za potez računara mora biti broj sekundi."}
    seed = data.get("seed")
    if seed is not None and type(seed) is not int:
        return {"ok": False, "reason": "Seed mora biti cijeli broj."}
    state = game_state(game)
    if state is None:
        return {"ok": False, "reason": "Lista poteza sadrži nedozvoljen potez."}
    if state["game_over"]:
        return {"ok": False, "reason": "Partija je završena."}
    settings = {**DEFAULT_SETTINGS, "time_limit": time_limit, "seed": seed}
    move, info = choose_move(game["width"], game["height"], game["removed"], game["moves"], settings)
    triangle = tuple((int(x), int(y)) for x, y in move)
    game["moves"].append(triangle)
    state = game_state(game)
    if state is None:
        return {"ok": False, "reason": "Računar je predložio nedozvoljen potez."}
    return {
        "ok": True,
        "move": [list(p) for p in triangle],
        "info": {"depth": int(info["depth"]), "nodes": int(info["nodes"]), "value": int(info["value"])},
        "state": state,
    }
