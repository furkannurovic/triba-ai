"""Experiment 5.2: the AI as first player on boards with at least one odd side.

python src/experiment_52.py trial     a few games, to see how long the full run takes
python src/experiment_52.py           the full run, results in results/e52/
python src/experiment_52.py summary   summary from the games saved so far (after a stopped run)

Part A, small boards: the solver finds every winning first move and judges every AI move.
Part B, larger boards: the AI plays first against four opponents and should never lose.
"""

import csv
import json
import os
import sys
import time
from multiprocessing import Pool

from experiment_51 import wilson_interval
from games import moves_as_points, play_ai_first
from measure_speed import BUDGETS_FILE, board_size
from opponents import OPPONENTS
from rules import apply_move_in_place, first_legal_moves, new_position
from seeds import MASTER_SEED, game_seed
from solver import solve, winning_moves

SMALL_BOARDS = ["2x3", "2x5", "3x3", "3x4", "3x5", "2x7", "3x6"]
LARGE_BOARDS = ["7x7", "9x9"]
SMALL_GAMES = 20    # per board and opponent
LARGE_GAMES = 50    # per board and opponent
TRIAL_GAMES = 2
BUDGET_BOARD = "10x10"   # all 5.2 boards use the 10 × 10 position budget
MAX_CANDIDATES = 200
ALL = 10**9
RESULTS = BUDGETS_FILE.parent / "e52"


def all_legal_moves(point_state, free_side, width):
    return first_legal_moves(point_state, free_side, width, ALL)


def first_move_facts(board):
    """Legal and winning first moves of the empty board, from the solver."""
    width, height = board_size(board)
    point_state, free_side = new_position(width, height, [])
    legal = all_legal_moves(point_state, free_side, width)
    return {"legal": len(legal), "winning": set(winning_moves(legal, width))}


def count_mistakes(width, height, moves):
    """AI moves (moves 1, 3, 5, ...) that turn a won position into a lost one."""
    point_state, free_side = new_position(width, height, [])
    mistakes = 0
    for number, move in enumerate(moves):
        ai_move = number % 2 == 0
        if ai_move:
            won_before, _ = solve(all_legal_moves(point_state, free_side, width), width)
        apply_move_in_place(point_state, free_side, width, move[0], move[1], move[2])
        if ai_move and won_before:
            opponent_won, _ = solve(all_legal_moves(point_state, free_side, width), width)
            if opponent_won:
                mistakes += 1
    return mistakes


def game_list(small_games, large_games, budget):
    games = []
    for board in SMALL_BOARDS + LARGE_BOARDS:
        count = small_games if board in SMALL_BOARDS else large_games
        for opponent in OPPONENTS:
            for number in range(count):
                games.append({"number": len(games), "board": board, "opponent": opponent, "budget": budget,
                              "label": f"e52/{board}/{opponent}/{number}"})
    return games


def play(game):
    width, height = board_size(game["board"])
    seed = game_seed(MASTER_SEED, game["label"])
    settings = {"max_nodes": game["budget"], "time_limit": None, "max_candidates": MAX_CANDIDATES}
    start = time.perf_counter()
    result = play_ai_first(width, height, [], game["opponent"], seed, settings)
    mistakes = None
    if game["board"] in SMALL_BOARDS:
        mistakes = count_mistakes(width, height, result["moves"])
    return {**game, "seed": seed, "ai_won": result["ai_won"], "mistakes": mistakes,
            "first_move": result["moves"][0], "moves": result["moves"],
            "seconds": time.perf_counter() - start}


def play_all(games, log_path):
    """Plays the games on all cores and saves each one as soon as it is finished."""
    results = []
    with Pool(os.cpu_count()) as pool, open(log_path, "w") as log:
        for result in pool.imap_unordered(play, games):
            results.append(result)
            log.write(json.dumps(result) + "\n")
            log.flush()
    return sorted(results, key=lambda r: r["number"])


def saved_results():
    lines = (RESULTS / "games.jsonl").read_text().splitlines()
    return sorted((json.loads(line) for line in lines), key=lambda r: r["number"])


def write_results(results, facts, budget):
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "lost").mkdir(exist_ok=True)
    with open(RESULTS / "games.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["label", "board", "opponent", "seed", "ai_won", "ai_mistakes", "move_count"])
        for r in results:
            writer.writerow([r["label"], r["board"], r["opponent"], r["seed"], r["ai_won"], r["mistakes"], len(r["moves"])])
            if not r["ai_won"]:
                width, height = board_size(r["board"])
                saved = {"label": r["label"], "seed": r["seed"], "width": width, "height": height,
                         "removed": [], "moves": moves_as_points(r["moves"], width)}
                (RESULTS / "lost" / (r["label"].replace("/", "_") + ".json")).write_text(json.dumps(saved) + "\n")

    lines = ["# Eksperiment 5.2: AI kao prvi igrač na tablama s neparnom stranicom", "",
             f"Glavni seed: {MASTER_SEED}. Pozicija po potezu: {budget} (kao na 10 × 10). "
             f"Protivnik pravi prva dva poteza slučajno.", "",
             "## Dio A: male table, svaki potez AI provjerava solver", "",
             "| Tabla | Prvih poteza | Dobitnih prvih poteza | Prvi potez AI dobitan | Partija | AI pobijedio | Greške AI |",
             "|---|---|---|---|---|---|---|"]
    for board in SMALL_BOARDS:
        rows = [r for r in results if r["board"] == board]
        if not rows:
            continue
        first_winning = "da" if tuple(rows[0]["first_move"]) in facts[board]["winning"] else "ne"
        lines.append(f"| {board} | {facts[board]['legal']} | {len(facts[board]['winning'])} | {first_winning} "
                     f"| {len(rows)} | {sum(r['ai_won'] for r in rows)} | {sum(r['mistakes'] for r in rows)} |")
    lines += ["", "## Dio B: veće table, AI igra prvi protiv četiri protivnika", "",
              "| Tabla | Protivnik | Partija | AI izgubio | 95% interval za udio poraza |",
              "|---|---|---|---|---|"]
    for board in LARGE_BOARDS:
        for opponent in OPPONENTS:
            rows = [r for r in results if r["board"] == board and r["opponent"] == opponent]
            if not rows:
                continue
            losses = sum(not r["ai_won"] for r in rows)
            low, high = wilson_interval(losses, len(rows))
            lines.append(f"| {board} | {opponent} | {len(rows)} | {losses} | {100 * low:.1f}–{100 * high:.1f} % |")
    (RESULTS / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    budget = json.loads(BUDGETS_FILE.read_text())[BUDGET_BOARD]["max_nodes"]
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    facts = {board: first_move_facts(board) for board in SMALL_BOARDS}
    if mode == "summary":
        write_results(saved_results(), facts, budget)
        return
    trial = mode == "trial"
    games = game_list(TRIAL_GAMES, TRIAL_GAMES, budget) if trial else game_list(SMALL_GAMES, LARGE_GAMES, budget)
    RESULTS.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    results = play_all(games, os.devnull if trial else RESULTS / "games.jsonl")
    elapsed = time.perf_counter() - start
    if trial:
        for board in SMALL_BOARDS + LARGE_BOARDS:
            rows = [r for r in results if r["board"] == board]
            count = SMALL_GAMES if board in SMALL_BOARDS else LARGE_GAMES
            estimate = sum(r["seconds"] for r in rows) * count / TRIAL_GAMES / os.cpu_count() / 60
            mistakes = sum(r["mistakes"] or 0 for r in rows)
            print(f"{board}: AI won {sum(r['ai_won'] for r in rows)}/{len(rows)}, mistakes {mistakes}, "
                  f"full run about {estimate:.1f} min")
        print(f"trial took {elapsed:.0f} s")
        return
    write_results(results, facts, budget)
    print(f"took {elapsed / 60:.1f} min")


if __name__ == "__main__":
    main()
