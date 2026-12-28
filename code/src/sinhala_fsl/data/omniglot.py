"""Omniglot loader.

Primary source: Hugging Face ``dpdl-benchmark/omniglot`` (schema inspected 2026-12-28:
features ``image`` (Image), ``alphabet`` (ClassLabel, 50), ``label`` (ClassLabel, 1623,
e.g. "Arcadian_0"); splits ``train`` = 19,280 images = 964 classes x 20 (Lake et al.
"background" set) and ``test`` = 13,180 = 659 classes x 20 ("evaluation" set)).
We use ``train`` as base classes and ``test`` as novel classes (disjoint alphabets).

Fallback: ``torchvision.datasets.Omniglot`` (background=True/False), downloaded to
``code/data_cache/``. Omniglot has no drawer field in either source, so groups are None.
"""
from __future__ import annotations

from .base import ImageRecords

HF_ID = "dpdl-benchmark/omniglot"
SPLITS = {"base": "train", "novel": "test"}


def _from_hf(split: str) -> ImageRecords:
    from datasets import load_dataset

    ds = load_dataset(HF_ID, split=SPLITS[split])
    names = ds.features["label"].names
    alpha_names = ds.features["alphabet"].names
    labels = [names[i] for i in ds["label"]]
    meta = [{"alphabet": alpha_names[a]} for a in ds["alphabet"]]
    images = ds  # lazy decode on access

    def load(i: int):
        return images[i]["image"].convert("L")

    return ImageRecords(labels, load, None, meta, name=f"omniglot_{split}")


def _from_torchvision(split: str) -> ImageRecords:
    from torchvision.datasets import Omniglot

    from ..utils import DATA_CACHE

    tv = Omniglot(str(DATA_CACHE), background=(split == "base"), download=True)
    chars = tv._characters  # "Alphabet/characterXX"
    labels = [chars[c] for _, c in tv._flat_character_images]
    meta = [{"alphabet": l.split("/")[0]} for l in labels]
    return ImageRecords(labels, lambda i: tv[i][0].convert("L"), None, meta, name=f"omniglot_{split}")


def load_omniglot(split: str = "novel", source: str = "auto") -> ImageRecords:
    """split: 'base' (background, 964 classes) or 'novel' (evaluation, 659 classes)."""
    if split not in SPLITS:
        raise ValueError(f"split must be one of {list(SPLITS)}")
    if source in ("auto", "hf"):
        try:
            return _from_hf(split)
        except Exception as e:  # network / schema problems
            if source == "hf":
                raise
            print(f"[omniglot] HF load failed ({type(e).__name__}: {e}); falling back to torchvision")
    return _from_torchvision(split)
