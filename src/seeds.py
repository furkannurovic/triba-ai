"""Seeds, so every game can be repeated."""

import hashlib

import numpy as np
from numba import njit

MASTER_SEED = 20261215


def game_seed(master_seed, label):
    text = str(master_seed) + ":" + label
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big")


@njit(cache=True)
def seed_numba(seed):
    # Numba has its own generator; a seed set from plain Python does not reach it.
    np.random.seed(seed)
