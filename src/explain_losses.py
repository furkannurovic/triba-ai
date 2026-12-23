"""Finds where and why the AI lost each saved game.

python src/explain_losses.py results/e51/lost   (writes results/e51/losses.csv)

For every AI move in a position the solver can judge, it checks whether a won position
was turned into a lost one. The first such move is the mistake, and its cause is:
- missing candidate: no winning move was among the moves the search looks at;
- search too shallow: a search with BIGGER_FACTOR times more positions finds a winning move;
- wrong evaluation: even the bigger search misses it;
- bug: the solver alone should have played this position perfectly.
The fixed column says whether the current AI plays a winning move in that position.
If the first position the solver can judge is already lost, the mistake came earlier,
in a position too big for the solver.
"""

import csv
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

from board import point_index
from candidates import candidate_moves
from measure_speed import BUDGETS_FILE
from rules import apply_move_in_place, first_legal_moves, new_position
from search import best_move
from solver import SOLVER_MOVES, winning_moves

REFEREE_MOVES = 200   # the solver judges positions with at most this many legal moves
BIGGER_FACTOR = 10
MAX_CANDIDATES = 200


def budget_for(width, height):
    budgets = json.loads(BUDGETS_FILE.read_text())
    return budgets.get(f"{width}x{height}", budgets["10x10"])["max_nodes"]


def mistake_cause(point_state, free_side, width, height, played, winning, legal_count, budget):
    if legal_count <= SOLVER_MOVES:
        return "bug"
    candidates = candidate_moves(point_state, free_side, width, height, MAX_CANDIDATES)
    if not any(move in candidates for move in winning):
        return "missing candidate"
    # the bigger search uses the solver as the AI did in 5.1, so only the search depth changes
    settings = {"max_nodes": budget * BIGGER_FACTOR, "time_limit": None, "max_candidates": MAX_CANDIDATES,
                "solver_moves": SOLVER_MOVES, "root_solver_moves": SOLVER_MOVES}
    move, _ = best_move(point_state, free_side, width, height, played, settings)
    if move in winning:
        return "search too shallow"
    return "wrong evaluation"


def plays_winning_move(point_state, free_side, width, height, played, winning):
    settings = {"max_nodes": budget_for(width, height), "time_limit": None, "max_candidates": MAX_CANDIDATES}
    move, _ = best_move(point_state, free_side, width, height, played, settings)
    return move in winning


def explain(game):
    width = game["width"]
    height = game["height"]
    ai_parity = 0 if game.get("ai_first", True) else 1
    moves = [tuple(sorted(point_index(x, y, width) for x, y in triangle)) for triangle in game["moves"]]
    point_state, free_side = new_position(width, height, game["removed"])
    for number, move in enumerate(moves):
        if number % 2 == ai_parity:
            legal = first_legal_moves(point_state, free_side, width, REFEREE_MOVES + 1)
            if len(legal) <= REFEREE_MOVES:
                winning = winning_moves(legal, width)
                if not winning:
                    return {"move": number + 1, "legal_moves": len(legal), "cause": "lost before the solver could judge", "fixed": ""}
                if move not in winning:
                    budget = budget_for(width, height)
                    cause = mistake_cause(point_state, free_side, width, height, moves[:number], winning, len(legal), budget)
                    fixed = plays_winning_move(point_state, free_side, width, height, moves[:number], winning)
                    return {"move": number + 1, "legal_moves": len(legal), "cause": cause, "fixed": "yes" if fixed else "no"}
        apply_move_in_place(point_state, free_side, width, move[0], move[1], move[2])
    return {"move": None, "legal_moves": None, "cause": "no mistake found", "fixed": ""}


def explain_file(path):
    game = json.loads(path.read_text())
    return {"label": game["label"], **explain(game)}


def main():
    folder = Path(sys.argv[1])
    with Pool(os.cpu_count()) as pool:
        rows = pool.map(explain_file, sorted(folder.glob("*.json")), chunksize=1)
    for row in rows:
        print(f"{row['label']}: move {row['move']}, {row['legal_moves']} legal moves, {row['cause']} {row['fixed']}")
    with open(folder.parent / "losses.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["label", "move", "legal_moves", "cause", "fixed"])
        writer.writeheader()
        writer.writerows(rows)
    causes = sorted(set(row["cause"] for row in rows))
    for cause in causes:
        print(f"{cause}: {sum(row['cause'] == cause for row in rows)}")
    print(f"fixed now: {sum(row['fixed'] == 'yes' for row in rows)} of {sum(row['fixed'] != '' for row in rows)} judged mistakes")


if __name__ == "__main__":
    main()
