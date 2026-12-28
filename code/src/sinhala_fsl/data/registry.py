"""Config-driven dataset access, so scripts work identically for Omniglot and Sinhala.

data config examples::

    {"name": "omniglot"}                                   # base = background, novel = evaluation
    {"name": "folder", "csv": "../data/processed/crops.csv",
     "novel_fraction": 0.3, "split_seed": 0}               # disjoint class split of the CSV
    {"name": "folder", "csv": "...", "novel_classes": ["ka", "ga", ...]}   # explicit
"""
from __future__ import annotations

from .base import ImageRecords, split_classes
from .folder import load_folder_dataset
from .omniglot import load_omniglot


def load_split(data_cfg: dict, split: str) -> ImageRecords:
    """split: 'base' (training classes), 'novel' (held-out test classes) or 'all'."""
    name = data_cfg["name"]
    if name == "omniglot":
        if split == "all":
            raise ValueError("use 'base' or 'novel' for omniglot")
        return load_omniglot(split, data_cfg.get("source", "auto"))
    if name == "folder":
        ds = load_folder_dataset(data_cfg.get("csv"), data_cfg.get("root"),
                                 data_cfg.get("group_column", "source_inscription"), name="folder")
        if split == "all":
            return ds
        if "novel_classes" in data_cfg:
            novel = sorted(set(data_cfg["novel_classes"]))
            base = sorted(set(ds.classes) - set(novel))
        else:
            base, novel = split_classes(ds.classes, data_cfg.get("novel_fraction", 0.3),
                                        data_cfg.get("split_seed", 0))
        return ds.subset_classes(base if split == "base" else novel, name=f"folder_{split}")
    raise ValueError(f"unknown dataset {name}")
