"""Template-set loader: script-evolution chart glyphs or rendered font glyphs used as
one-shot support sets (RQ6 / font-template setting).

CSV columns (header required)::

    path,letter,era

``letter`` must use the same label vocabulary as the ``class`` column of the crop
dataset so that support (templates) and query (crops) classes can be matched.
``era`` becomes the group, so you can restrict templates to one period.
"""
from __future__ import annotations

import csv
from pathlib import Path

from .base import ImageRecords
from .folder import _open


def load_template_set(csv_path: str | Path, root: str | Path | None = None, era: str | None = None,
                      name: str = "templates") -> ImageRecords:
    csv_path = Path(csv_path)
    base = Path(root) if root is not None else csv_path.parent
    paths, labels, meta = [], [], []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in ("path", "letter") if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{csv_path}: missing columns {missing}")
        for row in reader:
            if era is not None and (row.get("era") or "") != era:
                continue
            p = Path(row["path"])
            paths.append(p if p.is_absolute() else base / p)
            labels.append(row["letter"].strip())
            meta.append({"era": row.get("era"), "path": str(paths[-1])})
    groups = [m["era"] for m in meta]
    return ImageRecords(labels, lambda i: _open(paths[i]), groups, meta, name=name)
