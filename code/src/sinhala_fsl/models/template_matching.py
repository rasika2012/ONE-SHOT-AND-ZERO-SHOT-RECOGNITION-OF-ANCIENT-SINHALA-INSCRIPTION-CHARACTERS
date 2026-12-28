"""Classical pixel template-matching baseline.

Each image -> grayscale -> resize to ``size`` x ``size`` -> zero-mean, unit-norm vector.
The dot product of two such vectors is the zero-shift normalised cross-correlation
(NCC, i.e. Pearson correlation of pixel intensities). A query is assigned to the class
with the highest NCC, aggregated over that class's support images (max or mean).
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
import torch
from PIL import Image

from .base import FewShotMethod


class TemplateMatching(FewShotMethod):
    def __init__(self, size: int = 32, aggregate: str = "max"):
        self.size, self.aggregate = size, aggregate
        self.name = f"template_ncc{size}_{aggregate}"

    def embed(self, images: Sequence[Image.Image]) -> torch.Tensor:
        arr = np.stack([
            np.asarray(im.convert("L").resize((self.size, self.size), Image.BILINEAR), dtype=np.float32).ravel()
            for im in images])
        arr -= arr.mean(axis=1, keepdims=True)
        arr /= np.linalg.norm(arr, axis=1, keepdims=True) + 1e-8
        return torch.from_numpy(arr)

    def score(self, support, support_labels, query, n_way):
        ncc = query @ support.T  # (Q, S)
        out = torch.full((query.size(0), n_way), -2.0)
        for c in range(n_way):
            cols = ncc[:, support_labels == c]
            out[:, c] = cols.max(dim=1).values if self.aggregate == "max" else cols.mean(dim=1)
        return out
