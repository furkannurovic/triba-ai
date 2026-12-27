"""Plays every 20th saved game of each experiment again and checks it comes out the same.

python src/check_repeat.py   writes results/repeat_check.md

A game is the same when the winner and the number of moves match, and every move matches
where the moves were saved. The main 5.1 run is replayed with the AI as it was then:
the solver picks the AI's move only up to 60 legal moves.
"""

import csv
import json
import os
import time
from multiprocessing import Pool

from experiment_53 import solve_board, special_boards
from games import moves_as_points, play_ai_first, play_ai_vs_random
from measure_speed import BUDGETS_FILE, board_size
from seeds import MASTER_SEED, game_seed
from solver import SOLVER_MOVES

SAMPLE_EVERY = 20
MAX_CANDIDATES = 200
RESULTS = BUDGETS_FILE.parent
EVEN_BOARDS = [(2, 2), (2, 4), (2, 6), (4, 4), (2, 8), (2, 10)]


def same_json(a, b):
    return json.loads(json.dumps(a)) == json.loads(json.dumps(b))


def lost_moves(folder):
    """Saved moves of lost games, by label."""
    moves = {}
    for path in (folder / "lost").glob("*.json"):
        game = json.loads(path.read_text())
        moves[game["label"]] = game["moves"]
    return moves


def check_game(task):
    kind, label, seed, budget, saved = task
    same_seed = seed == game_seed(MASTER_SEED, label)
    settings = {"max_nodes": budget, "time_limit": None, "max_candidates": MAX_CANDIDATES}
    if kind == "5.1":
        settings = {**settings, "root_solver_moves": SOLVER_MOVES, "solver_moves": SOLVER_MOVES}
    if kind in ("5.1", "5.1 provjera popravke", "5.3 posebne table"):
        width, height, removed = saved["width"], saved["height"], saved["removed"]
        result = play_ai_vs_random(width, height, removed, saved["ai_first"], seed, settings)
        moves = moves_as_points(result["moves"], width)
    else:
        width, height = board_size(saved["board"])
        result = play_ai_first(width, height, [], saved["opponent"], seed, settings)
        moves = result["moves"]
    same = same_seed and result["ai_won"] == saved["ai_won"] and len(moves) == saved["move_count"]
    if saved["moves"] is not None:
        same = same and same_json(moves, saved["moves"])
    return kind, label, same


def check_even_board(task):
    width, height, saved = task
    result = solve_board(width, height)
    keys = ["first_moves", "winning_first_moves", "grundy"]
    same = all(str(result[key]) == saved[key] for key in keys)
    return "5.3 parne table", f"{width}x{height}", same


def sample(rows):
    return [row for number, row in enumerate(rows) if number % SAMPLE_EVERY == 0]


def game_tasks():
    budgets = json.loads(BUDGETS_FILE.read_text())
    tasks = []

    lost = lost_moves(RESULTS / "e51")
    for row in sample(list(csv.DictReader(open(RESULTS / "e51" / "games.csv")))):
        width, height = board_size(row["board"])
        saved = {"width": width, "height": height, "removed": [], "ai_first": row["ai_first"] == "True",
                 "ai_won": row["ai_won"] == "True", "move_count": int(row["move_count"]),
                 "moves": lost.get(row["label"])}
        tasks.append(("5.1", row["label"], int(row["seed"]), budgets[row["board"]]["max_nodes"], saved))

    for path, kind in [(RESULTS / "e51" / "after_fix" / "games.jsonl", "5.1 provjera popravke"),
                       (RESULTS / "e52" / "games.jsonl", "5.2")]:
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        for row in sample(sorted(rows, key=lambda r: r["number"])):
            width, height = board_size(row["board"])
            saved = {"width": width, "height": height, "removed": [], "board": row["board"],
                     "opponent": row.get("opponent"), "ai_first": row.get("ai_first", True),
                     "ai_won": row["ai_won"], "move_count": len(row["moves"]), "moves": row["moves"]}
            tasks.append((kind, row["label"], row["seed"], row["budget"], saved))

    boards = {name: (width, height, removed) for name, width, height, removed in special_boards()}
    lost = lost_moves(RESULTS / "e53")
    for row in sample(list(csv.DictReader(open(RESULTS / "e53" / "special_games.csv")))):
        width, height, removed = boards[row["board"]]
        saved = {"width": width, "height": height, "removed": removed, "ai_first": row["ai_first"] == "True",
                 "ai_won": row["ai_won"] == "True", "move_count": int(row["move_count"]),
                 "moves": lost.get(row["label"])}
        tasks.append(("5.3 posebne table", row["label"], int(row["seed"]), budgets["10x10"]["max_nodes"], saved))
    return tasks


def even_board_tasks():
    rows = {row["board"]: row for row in csv.DictReader(open(RESULTS / "e53" / "even_boards.csv"))}
    return [(width, height, rows[f"{width}x{height}"]) for width, height in EVEN_BOARDS]


def main():
    start = time.perf_counter()
    with Pool(os.cpu_count()) as pool:
        checks = pool.map(check_game, game_tasks(), chunksize=1)
        checks += pool.map(check_even_board, even_board_tasks(), chunksize=1)
    kinds = []
    for kind, _, _ in checks:
        if kind not in kinds:
            kinds.append(kind)
    lines = ["# Provjera ponovljivosti", "",
             f"Svaka {SAMPLE_EVERY}. sačuvana partija iz svakog eksperimenta odigrana je ponovo iz istog seeda. "
             "Partija je ista kad se poklapaju pobjednik i broj poteza, i svaki potez kad su potezi sačuvani. "
             "Parne table iz eksperimenta 5.3 koje solver riješi za nekoliko sekundi riješene su ponovo.", "",
             "| Eksperiment | Provjereno | Isto |", "|---|---|---|"]
    for kind in kinds:
        rows = [same for k, _, same in checks if k == kind]
        lines.append(f"| {kind} | {len(rows)} | {sum(rows)} |")
    different = [f"- {kind}: {label}" for kind, label, same in checks if not same]
    if different:
        lines += ["", "Razlike:", ""] + different
    (RESULTS / "repeat_check.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"took {(time.perf_counter() - start) / 60:.1f} min")


if __name__ == "__main__":
    main()
