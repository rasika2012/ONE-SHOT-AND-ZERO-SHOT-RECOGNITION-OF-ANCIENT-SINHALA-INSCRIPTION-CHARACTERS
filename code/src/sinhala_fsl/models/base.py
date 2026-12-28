"""Common method interface used by evaluate.py.

A *method* turns PIL images into vectors (``embed``) and scores queries against a
support set (``score``). The default ``score`` is the nearest-prototype classifier.
"""
from __future__ import annotations

from typing import Sequence

import torch
from PIL import Image

from ..classify import prototype_scores


class FewShotMethod:
    name: str = "method"
    metric: str = "cosine"

    def embed(self, images: Sequence[Image.Image]) -> torch.Tensor:  # (B, D) on CPU
        raise NotImplementedError

    def score(self, support: torch.Tensor, support_labels: torch.Tensor, query: torch.Tensor,
              n_way: int) -> torch.Tensor:
        return prototype_scores(support, support_labels, query, n_way, self.metric)


def to_rgb(im: Image.Image) -> Image.Image:
    return im if im.mode == "RGB" else im.convert("RGB")
