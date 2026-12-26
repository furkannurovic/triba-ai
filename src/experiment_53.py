"""Experiment 5.3: small even boards solved exactly, and the AI on special boards.

python src/experiment_53.py   results in results/e53/

Part A: for boards with both sides even, the solver says who wins with perfect play,
which first moves win and the Grundy value of the empty board.
Part B: the AI plays the random player on boards with removed points.
"""

import csv
import json
import os
import time
from multiprocessing import Pool, TimeoutError

from experiment_51 import wilson_interval
from games import moves_as_points, play_ai_vs_random
from measure_speed import BUDGETS_FILE
from rules import first_legal_moves, new_position
from seeds import MASTER_SEED, game_seed
from solver import prepare, value_after

EVEN_BOARDS = [(2, 2), (2, 4), (2, 6), (4, 4), (2, 8), (2, 10), (4, 6), (2, 12), (6, 6)]
SOLVE_MINUTES = 10   # a board the solver has not finished in this time is reported as not solved
SPECIAL_GAMES = 40   # per board, the AI plays first in half of them
MAX_CANDIDATES = 200
RESULTS = BUDGETS_FILE.parent / "e53"


def special_boards():
    """Name, width, height and removed points of each special board."""
    hole = [(x, y) for x in (3, 4) for y in (3, 4)]
    l_shape = [(x, y) for x in range(5, 10) for y in range(5)]
    cross = [(x, y) for x in range(9) for y in range(9) if (x < 3 or x > 5) and (y < 3 or y > 5)]
    frame = [(x, y) for x in range(2, 6) for y in range(2, 6)]
    return [
        ("8x8 s rupom 2 × 2 u sredini", 8, 8, hole),
        ("10x10 u obliku slova L", 10, 10, l_shape),
        ("9x9 u obliku krsta", 9, 9, cross),
        ("8x8 kao okvir širine 2", 8, 8, frame),
    ]


def file_name(label):
    name = label.replace("/", "_").replace(" ", "_").replace("×", "x").replace("š", "s")
    return name + ".json"


def mex(values):
    value = 0
    while value in values:
        value += 1
    return value


def solve_board(width, height):
    start = time.perf_counter()
    point_state, free_side = new_position(width, height, [])
    moves = first_legal_moves(point_state, free_side, width, 10**9)
    touching, points = prepare(moves, width)
    seen = {}
    values = [value_after(i, touching, points, seen) for i in range(len(moves))]
    winning = [moves[i] for i in range(len(moves)) if values[i] == 0]
    return {"board": f"{width}x{height}", "first_moves": len(moves), "winning_first_moves": len(winning),
            "grundy": mex(set(values)), "first_player_wins": len(winning) > 0,
            "seconds": round(time.perf_counter() - start, 2)}


def solve_all():
    """Solves the boards in parallel and stops waiting after SOLVE_MINUTES."""
    deadline = time.perf_counter() + SOLVE_MINUTES * 60
    pool = Pool(os.cpu_count())
    jobs = [(width, height, pool.apply_async(solve_board, (width, height))) for width, height in EVEN_BOARDS]
    results = []
    for width, height, job in jobs:
        try:
            results.append(job.get(timeout=max(0.0, deadline - time.perf_counter())))
        except TimeoutError:
            results.append({"board": f"{width}x{height}", "first_moves": None, "winning_first_moves": None,
                            "grundy": None, "first_player_wins": None, "seconds": None})
    pool.terminate()
    return results


def play_special(game):
    name, width, height, removed, ai_first, budget, label = game
    seed = game_seed(MASTER_SEED, label)
    settings = {"max_nodes": budget, "time_limit": None, "max_candidates": MAX_CANDIDATES}
    result = play_ai_vs_random(width, height, removed, ai_first, seed, settings)
    return {"label": label, "name": name, "width": width, "height": height, "removed": removed,
            "ai_first": ai_first, "seed": seed, "ai_won": result["ai_won"],
            "moves": moves_as_points(result["moves"], width)}


def play_all_special(budget):
    games = []
    for name, width, height, removed in special_boards():
        for number in range(SPECIAL_GAMES):
            label = f"e53/{width}x{height}/{name}/{number}"
            games.append((name, width, height, removed, number % 2 == 0, budget, label))
    with Pool(os.cpu_count()) as pool:
        return pool.map(play_special, games, chunksize=1)


def write_results(solved, special, budget):
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "lost").mkdir(exist_ok=True)
    with open(RESULTS / "even_boards.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(solved[0].keys()))
        writer.writeheader()
        writer.writerows(solved)
    with open(RESULTS / "special_games.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["label", "board", "ai_first", "seed", "ai_won", "move_count"])
        for r in special:
            writer.writerow([r["label"], r["name"], r["ai_first"], r["seed"], r["ai_won"], len(r["moves"])])
            if not r["ai_won"]:
                saved = {"label": r["label"], "seed": r["seed"], "ai_first": r["ai_first"], "width": r["width"],
                         "height": r["height"], "removed": r["removed"], "moves": r["moves"]}
                (RESULTS / "lost" / file_name(r["label"])).write_text(json.dumps(saved, ensure_ascii=False) + "\n")

    lines = ["# Eksperiment 5.3: male parne table i posebne table", "",
             "## Dio A: ko pobjeđuje na malim parnim tablama uz savršenu igru", "",
             "| Tabla | Prvih poteza | Pobjeđuje | Dobitnih prvih poteza | Grundy vrijednost | Sekundi |",
             "|---|---|---|---|---|---|"]
    for r in solved:
        if r["first_moves"] is None:
            lines.append(f"| {r['board']} | | nije riješeno za {SOLVE_MINUTES} min | | | |")
            continue
        winner = "prvi igrač" if r["first_player_wins"] else "drugi igrač"
        lines.append(f"| {r['board']} | {r['first_moves']} | {winner} | {r['winning_first_moves']} "
                     f"| {r['grundy']} | {r['seconds']} |")
    lines += ["", f"## Dio B: AI protiv slučajnog igrača na posebnim tablama ({budget} pozicija po potezu)", "",
              "| Tabla | Izbačenih tačaka | AI prvi | AI drugi | Ukupno | 95% interval |",
              "|---|---|---|---|---|---|"]
    for name, width, height, removed in special_boards():
        rows = [r for r in special if r["name"] == name]
        first = [r for r in rows if r["ai_first"]]
        second = [r for r in rows if not r["ai_first"]]
        wins = sum(r["ai_won"] for r in rows)
        low, high = wilson_interval(wins, len(rows))
        lines.append(f"| {name} | {len(removed)} | {sum(r['ai_won'] for r in first)}/{len(first)} "
                     f"| {sum(r['ai_won'] for r in second)}/{len(second)} | {wins}/{len(rows)} "
                     f"| {100 * low:.1f}–{100 * high:.1f} % |")
    (RESULTS / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    budget = json.loads(BUDGETS_FILE.read_text())["10x10"]["max_nodes"]
    start = time.perf_counter()
    solved = solve_all()
    special = play_all_special(budget)
    write_results(solved, special, budget)
    print(f"took {(time.perf_counter() - start) / 60:.1f} min")


if __name__ == "__main__":
    main()
