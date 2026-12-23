"""Experiment 5.1: the AI against the random player.

python src/experiment_51.py trial     20 games per board, to see how long the full run takes
python src/experiment_51.py           1000 games per board, results in results/e51/
python src/experiment_51.py check     the first 100 games per board again, with the current AI, results in results/e51/after_fix/
python src/experiment_51.py summary   summary from the games saved so far (after a stopped run)

Half the games the AI plays first, half second. Every game has its own seed, made from
its label, so any single game can be played again exactly.
"""

import csv
import json
import math
import os
import sys
import time
from multiprocessing import Pool

from games import moves_as_points, play_ai_vs_random
from measure_speed import BUDGETS_FILE, board_size
from seeds import MASTER_SEED, game_seed

BOARDS = ["6x6", "10x10", "20x20"]
GAMES = 1000   # per board
TRIAL_GAMES = 20
CHECK_GAMES = 100
MAX_CANDIDATES = 200
RESULTS = BUDGETS_FILE.parent / "e51"


def wilson_interval(wins, games, z=1.96):
    """95% interval for the true win rate."""
    p = wins / games
    center = (p + z * z / (2 * games)) / (1 + z * z / games)
    half = z * math.sqrt(p * (1 - p) / games + z * z / (4 * games * games)) / (1 + z * z / games)
    return center - half, center + half


def game_list(games_per_board, budgets):
    games = []
    for board in BOARDS:
        for number in range(games_per_board):
            ai_first = number % 2 == 0
            side = "first" if ai_first else "second"
            games.append({"number": len(games), "board": board, "ai_first": ai_first,
                          "budget": budgets[board]["max_nodes"], "label": f"e51/{board}/{side}/{number}"})
    return games


def play(game):
    width, height = board_size(game["board"])
    seed = game_seed(MASTER_SEED, game["label"])
    settings = {"max_nodes": game["budget"], "time_limit": None, "max_candidates": MAX_CANDIDATES}
    start = time.perf_counter()
    result = play_ai_vs_random(width, height, [], game["ai_first"], seed, settings)
    return {
        **game,
        "seed": seed,
        "ai_won": result["ai_won"],
        "moves": moves_as_points(result["moves"], width),
        "seconds": time.perf_counter() - start,
    }


def play_all(games, log_path):
    """Plays the games on all cores and saves each one as soon as it is finished."""
    results = []
    with Pool(os.cpu_count()) as pool, open(log_path, "w") as log:
        for result in pool.imap_unordered(play, games):
            results.append(result)
            log.write(json.dumps(result) + "\n")
            log.flush()
    return sorted(results, key=lambda r: r["number"])


def saved_results(folder):
    lines = (folder / "games.jsonl").read_text().splitlines()
    return sorted((json.loads(line) for line in lines), key=lambda r: r["number"])


def write_results(results, budgets, folder, title):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "lost").mkdir(exist_ok=True)
    with open(folder / "games.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["label", "board", "ai_first", "seed", "ai_won", "move_count"])
        for r in results:
            writer.writerow([r["label"], r["board"], r["ai_first"], r["seed"], r["ai_won"], len(r["moves"])])
            if not r["ai_won"]:
                width, height = board_size(r["board"])
                saved = {"label": r["label"], "seed": r["seed"], "ai_first": r["ai_first"],
                         "width": width, "height": height, "removed": [], "moves": r["moves"]}
                name = r["label"].replace("/", "_") + ".json"
                (folder / "lost" / name).write_text(json.dumps(saved) + "\n")

    lines = [f"# {title}", "",
             f"Glavni seed: {MASTER_SEED}. Kandidata po poziciji najviše: {MAX_CANDIDATES}.", "",
             "| Tabla | Pozicija po potezu | AI prvi | AI drugi | Ukupno | 95% interval |",
             "|---|---|---|---|---|---|"]
    for board in BOARDS:
        rows = [r for r in results if r["board"] == board]
        if not rows:
            continue
        first = [r for r in rows if r["ai_first"]]
        second = [r for r in rows if not r["ai_first"]]
        wins = sum(r["ai_won"] for r in rows)
        low, high = wilson_interval(wins, len(rows))
        lines.append(f"| {board} | {budgets[board]['max_nodes']} "
                     f"| {sum(r['ai_won'] for r in first)}/{len(first)} "
                     f"| {sum(r['ai_won'] for r in second)}/{len(second)} "
                     f"| {wins}/{len(rows)} | {100 * low:.1f}–{100 * high:.1f} % |")
    (folder / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    budgets = json.loads(BUDGETS_FILE.read_text())
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    folder = RESULTS / "after_fix" if mode == "check" else RESULTS
    title = "Eksperiment 5.1: AI protiv slučajnog igrača"
    if mode == "check":
        title += ", provjera popravke (prvih 100 partija po tabli)"
    if mode == "summary":
        write_results(saved_results(folder), budgets, folder, title)
        return
    trial = mode == "trial"
    count = TRIAL_GAMES if trial else CHECK_GAMES if mode == "check" else GAMES
    games = game_list(count, budgets)
    folder.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    results = play_all(games, os.devnull if trial else folder / "games.jsonl")
    elapsed = time.perf_counter() - start
    if trial:
        for board in BOARDS:
            seconds = sum(r["seconds"] for r in results if r["board"] == board)
            wins = sum(r["ai_won"] for r in results if r["board"] == board)
            estimate = seconds * GAMES / TRIAL_GAMES / os.cpu_count() / 60
            print(f"{board}: AI won {wins}/{TRIAL_GAMES}, full run about {estimate:.0f} min")
        print(f"trial took {elapsed:.0f} s")
        return
    write_results(results, budgets, folder, title)
    print(f"took {elapsed / 60:.1f} min")


if __name__ == "__main__":
    main()
