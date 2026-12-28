"""Common dataset abstraction used by episodes, evaluation and training.

Every dataset is a list of records; record ``i`` has a class label (str), an optional
group (e.g. ``source_inscription``) and free-form metadata. Images are loaded lazily
via :meth:`ImageRecords.load` as PIL images, so in-memory (Hugging Face) and on-disk
(folder/CSV) datasets look identical to the rest of the code.
"""
from __future__ import annotations

import hashlib
from typing import Callable, Sequence

from PIL import Image


class ImageRecords:
    def __init__(
        self,
        labels: Sequence[str],
        loader: Callable[[int], Image.Image],
        groups: Sequence[str | None] | None = None,
        meta: Sequence[dict] | None = None,
        name: str = "dataset",
    ):
        self.labels = [str(l) for l in labels]
        self._loader = loader
        self.groups = list(groups) if groups is not None else [None] * len(self.labels)
        self.meta = list(meta) if meta is not None else [{} for _ in self.labels]
        self.name = name
        assert len(self.groups) == len(self.labels) == len(self.meta)

    def __len__(self) -> int:
        return len(self.labels)

    def load(self, idx: int) -> Image.Image:
        return self._loader(int(idx))

    @property
    def classes(self) -> list[str]:
        return sorted(set(self.labels))

    def indices_by_class(self) -> dict[str, list[int]]:
        out: dict[str, list[int]] = {}
        for i, l in enumerate(self.labels):
            out.setdefault(l, []).append(i)
        return out

    def subset_classes(self, classes: Sequence[str], name: str | None = None) -> "ImageRecords":
        keep = set(classes)
        idx = [i for i, l in enumerate(self.labels) if l in keep]
        return self.subset(idx, name=name)

    def subset(self, indices: Sequence[int], name: str | None = None) -> "ImageRecords":
        indices = list(indices)
        parent = self
        return ImageRecords(
            [self.labels[i] for i in indices],
            lambda j: parent.load(indices[j]),
            [self.groups[i] for i in indices],
            [self.meta[i] for i in indices],
            name=name or f"{self.name}[subset]",
        )

    def fingerprint(self) -> str:
        """Hash of the label sequence; stored in episode files to detect mismatches."""
        h = hashlib.sha1("\n".join(self.labels).encode()).hexdigest()
        return f"{len(self)}:{h[:16]}"


def split_classes(classes: Sequence[str], novel_fraction: float, seed: int = 0) -> tuple[list[str], list[str]]:
    """Deterministic disjoint base/novel class split."""
    import random

    cls = sorted(classes)
    rng = random.Random(seed)
    rng.shuffle(cls)
    n_novel = max(1, int(round(len(cls) * novel_fraction)))
    return sorted(cls[n_novel:]), sorted(cls[:n_novel])
