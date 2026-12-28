"""Small shared helpers: device selection, seeding, paths."""
from __future__ import annotations

import random
from pathlib import Path

import numpy as np
import torch

REPO_ROOT = Path(__file__).resolve().parents[2]  # .../code
EXPERIMENTS_DIR = REPO_ROOT.parent / "experiments"  # ../experiments relative to repo root
DATA_CACHE = REPO_ROOT / "data_cache"


def get_device(pref: str = "auto") -> torch.device:
    """Return 'cuda' > 'mps' > 'cpu' for pref='auto', or the requested device."""
    if pref != "auto":
        return torch.device(pref)
    if torch.cuda.is_available():
        return torch.device("cuda")
    if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
