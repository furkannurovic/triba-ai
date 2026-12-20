"""Turns a target time per move into a fixed number of positions per move.

Experiments use positions, not seconds, so every game comes out the same on any computer.
Run: python src/measure_speed.py   (writes results/budgets.json)
"""

import json
import statistics
from pathlib import Path

from games import play_ai_vs_random
from seeds import MASTER_SEED, game_seed

# board: (target seconds per move, games to measure)
TARGETS = {"6x6": (0.1, 20), "10x10": (0.25, 10), "20x20": (0.5, 4)}
BUDGETS_FILE = Path(__file__).resolve().parent.parent / "results" / "budgets.json"


def board_size(board):
    width, height = board.split("x")
    return int(width), int(height)


def measure(board, seconds, games):
    width, height = board_size(board)
    settings = {"max_nodes": None, "time_limit": seconds, "max_candidates": 200}
    nodes = []
    for number in range(games):
        seed = game_seed(MASTER_SEED, f"speed/{board}/{number}")
        nodes += play_ai_vs_random(width, height, [], number % 2 == 0, seed, settings)["nodes"]
    return nodes


def main():
    measure("6x6", 0.01, 1)   # compile everything before measuring
    budgets = {}
    for board, (seconds, games) in TARGETS.items():
        nodes = measure(board, seconds, games)
        budget = int(statistics.median(nodes))
        budgets[board] = {"target_seconds": seconds, "max_nodes": budget, "measured_moves": len(nodes)}
        print(f"{board}: {seconds} s per move is about {budget} positions ({len(nodes)} moves measured)")
    BUDGETS_FILE.parent.mkdir(exist_ok=True)
    BUDGETS_FILE.write_text(json.dumps(budgets, indent=2) + "\n")


if __name__ == "__main__":
    main()
