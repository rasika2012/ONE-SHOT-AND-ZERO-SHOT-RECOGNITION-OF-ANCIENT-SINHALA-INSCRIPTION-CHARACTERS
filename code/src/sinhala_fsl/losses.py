"""Metric-learning losses, written out explicitly (no external library).

All functions take a batch of embeddings ``z`` (B x D) and integer labels ``y`` (B,).
Pairs/triplets are mined inside the batch, so use a P-classes x K-samples sampler.
"""
from __future__ import annotations

import math

import torch
import torch.nn as nn
import torch.nn.functional as F


def pairwise_distances(z: torch.Tensor) -> torch.Tensor:
    """Euclidean distance matrix (B x B), numerically safe at zero."""
    d2 = torch.cdist(z, z, p=2).pow(2)
    return d2.clamp_min(1e-12).sqrt() * (d2 > 1e-12)


def contrastive_loss(z: torch.Tensor, y: torch.Tensor, margin: float = 1.0) -> torch.Tensor:
    """Hadsell et al. (2006) over all in-batch pairs:
    L = y_ij * d^2 + (1 - y_ij) * max(0, m - d)^2, averaged separately over positive
    and negative pairs (so class imbalance in pair counts does not dominate)."""
    d = pairwise_distances(z)
    same = y[:, None] == y[None, :]
    eye = torch.eye(len(y), dtype=torch.bool, device=z.device)
    pos = same & ~eye
    neg = ~same
    l_pos = d[pos].pow(2).mean() if pos.any() else z.sum() * 0
    l_neg = F.relu(margin - d[neg]).pow(2).mean() if neg.any() else z.sum() * 0
    return l_pos + l_neg


def triplet_loss_semihard(z: torch.Tensor, y: torch.Tensor, margin: float = 0.2) -> torch.Tensor:
    """Schroff et al. (2015) semi-hard mining. For each (anchor, positive) pair pick the
    closest negative with d(a,p) < d(a,n) < d(a,p)+margin; if none exists use the
    hardest negative (closest overall). Loss = mean max(0, d_ap - d_an + margin)."""
    d = pairwise_distances(z)
    same = y[:, None] == y[None, :]
    eye = torch.eye(len(y), dtype=torch.bool, device=z.device)
    pos_mask = same & ~eye
    neg_mask = ~same
    a_idx, p_idx = pos_mask.nonzero(as_tuple=True)
    if len(a_idx) == 0 or not neg_mask.any():
        return z.sum() * 0
    d_ap = d[a_idx, p_idx]                      # (T,)
    d_an_all = d[a_idx]                         # (T, B)
    negs = neg_mask[a_idx]                      # (T, B)
    big = torch.finfo(d.dtype).max
    semi = negs & (d_an_all > d_ap[:, None]) & (d_an_all < d_ap[:, None] + margin)
    d_semi = torch.where(semi, d_an_all, torch.full_like(d_an_all, big)).min(dim=1).values
    d_hard = torch.where(negs, d_an_all, torch.full_like(d_an_all, big)).min(dim=1).values
    d_an = torch.where(semi.any(dim=1), d_semi, d_hard)
    return F.relu(d_ap - d_an + margin).mean()


class ArcFaceLoss(nn.Module):
    """Deng et al. (2019) additive angular margin: logits = s * cos(theta + m) for the
    true class, s * cos(theta) otherwise, then cross-entropy."""

    def __init__(self, embed_dim: int, num_classes: int, scale: float = 30.0, margin: float = 0.5):
        super().__init__()
        self.W = nn.Parameter(torch.randn(num_classes, embed_dim) * 0.01)
        self.s, self.m = scale, margin

    def forward(self, z: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
        cos = F.linear(F.normalize(z), F.normalize(self.W)).clamp(-1 + 1e-7, 1 - 1e-7)
        theta = torch.acos(cos)
        target = torch.cos(theta + self.m)
        # keep monotonic when theta + m > pi (standard "easy margin" fallback)
        target = torch.where(theta + self.m < math.pi, target, cos - self.m * math.sin(self.m))
        onehot = F.one_hot(y, cos.size(1)).bool()
        logits = self.s * torch.where(onehot, target, cos)
        return F.cross_entropy(logits, y)


def build_loss(name: str, embed_dim: int, num_classes: int | None = None, **kw):
    """Return a callable loss(z, y) and the list of extra trainable parameters."""
    name = name.lower()
    if name == "contrastive":
        m = kw.get("margin", 1.0)
        return (lambda z, y: contrastive_loss(z, y, m)), []
    if name in ("triplet", "triplet_semihard"):
        m = kw.get("margin", 0.2)
        return (lambda z, y: triplet_loss_semihard(z, y, m)), []
    if name == "arcface":
        assert num_classes is not None, "ArcFace needs num_classes"
        mod = ArcFaceLoss(embed_dim, num_classes, kw.get("scale", 30.0), kw.get("margin", 0.5))
        return mod, list(mod.parameters())
    raise ValueError(f"unknown loss {name}")
