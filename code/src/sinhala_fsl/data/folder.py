"""Generic folder + metadata-CSV loader (how the Sinhala inscription crops will arrive).

CSV columns (header required)::

    path,class,era,source_inscription,degradation

``path`` is relative to the CSV's directory (or ``root`` if given) or absolute.
``source_inscription`` is used as the *group* so episodes can avoid putting support
and query crops from the same inscription together (leakage control).
If no CSV is given, an ImageFolder layout ``root/<class>/<img>`` is used instead.
"""
from __future__ import annotations

import csv
from pathlib import Path

from PIL import Image

from .base import ImageRecords

IMG_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}
REQUIRED = ["path", "class"]
OPTIONAL = ["era", "source_inscription", "degradation"]


def _open(path: Path) -> Image.Image:
    with Image.open(path) as im:
        return im.convert("L").copy()


def load_folder_dataset(
    csv_path: str | Path | None = None,
    root: str | Path | None = None,
    group_column: str = "source_inscription",
    name: str = "folder",
) -> ImageRecords:
    if csv_path is None and root is None:
        raise ValueError("Provide csv_path or root")
    paths: list[Path] = []
    labels: list[str] = []
    meta: list[dict] = []
    if csv_path is not None:
        csv_path = Path(csv_path)
        base = Path(root) if root is not None else csv_path.parent
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
            if missing:
                raise ValueError(f"{csv_path}: missing columns {missing}")
            for row in reader:
                p = Path(row["path"])
                paths.append(p if p.is_absolute() else base / p)
                labels.append(row["class"].strip())
                meta.append({k: row.get(k) for k in OPTIONAL if k in row} | {"path": str(paths[-1])})
    else:
        root = Path(root)
        for cdir in sorted(d for d in root.iterdir() if d.is_dir()):
            for p in sorted(cdir.iterdir()):
                if p.suffix.lower() in IMG_EXT:
                    paths.append(p)
                    labels.append(cdir.name)
                    meta.append({"path": str(p)})
    groups = [m.get(group_column) or None for m in meta]
    return ImageRecords(labels, lambda i: _open(paths[i]), groups, meta, name=name)
