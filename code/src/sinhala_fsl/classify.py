"""Nearest-prototype few-shot classifier (Snell et al. 2017) over fixed embeddings."""
from __future__ import annotations

import torch
import torch.nn.functional as F


def prototypes(support: torch.Tensor, support_labels: torch.Tensor, n_way: int) -> torch.Tensor:
    """Mean embedding per class -> (N x D)."""
    D = support.size(1)
    protos = torch.zeros(n_way, D, dtype=support.dtype, device=support.device)
    protos.index_add_(0, support_labels, support)
    counts = torch.bincount(support_labels, minlength=n_way).clamp_min(1).to(support.dtype)
    return protos / counts[:, None]


def prototype_scores(support: torch.Tensor, support_labels: torch.Tensor, query: torch.Tensor,
                     n_way: int, metric: str = "cosine") -> torch.Tensor:
    """Scores (Q x N); higher = more similar. ``cosine`` L2-normalises embeddings first
    (and the prototypes); ``l2`` returns negative squared Euclidean distance."""
    if metric == "cosine":
        support, query = F.normalize(support, dim=1), F.normalize(query, dim=1)
        p = F.normalize(prototypes(support, support_labels, n_way), dim=1)
        return query @ p.T
    if metric == "l2":
        p = prototypes(support, support_labels, n_way)
        return -torch.cdist(query, p).pow(2)
    raise ValueError(metric)


def predict(support, support_labels, query, n_way, metric="cosine") -> torch.Tensor:
    return prototype_scores(support, support_labels, query, n_way, metric).argmax(dim=1)
