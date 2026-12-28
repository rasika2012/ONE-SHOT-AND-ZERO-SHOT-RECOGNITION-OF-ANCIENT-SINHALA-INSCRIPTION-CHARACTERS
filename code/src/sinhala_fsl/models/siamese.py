"""Siamese / embedding network: timm backbone + MLP projection head -> L2-normalised
embedding. "Siamese" = the same weights embed both items of a pair/triplet; training
uses in-batch pairs (contrastive), triplets (semi-hard) or ArcFace (see losses.py)."""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms as T

from .base import FewShotMethod


class EmbeddingNet(nn.Module):
    def __init__(self, backbone: str = "resnet18", pretrained: bool = True, embed_dim: int = 128,
                 in_chans: int = 1, hidden_dim: int = 512):
        super().__init__()
        import timm

        self.backbone = timm.create_model(backbone, pretrained=pretrained, num_classes=0, in_chans=in_chans)
        feat = self.backbone.num_features
        self.head = nn.Sequential(nn.Linear(feat, hidden_dim), nn.BatchNorm1d(hidden_dim),
                                  nn.ReLU(inplace=True), nn.Linear(hidden_dim, embed_dim))
        self.embed_dim = embed_dim

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.head(self.backbone(x)), dim=1)


def make_transforms(image_size: int, in_chans: int = 1, train: bool = False, aug: dict | None = None):
    """Grayscale pipeline. Augmentations follow literature/README.md §3: small rotations,
    elastic warp, NO horizontal flip (would turn a letter into a different/invalid one)."""
    aug = aug or {}
    ops: list = [T.Grayscale(num_output_channels=in_chans)]
    if train:
        ops.append(T.RandomAffine(degrees=aug.get("rotation", 10), translate=(0.05, 0.05),
                                  scale=(0.9, 1.1), fill=255))
        if aug.get("elastic", 0) > 0:
            ops.append(T.RandomApply([T.ElasticTransform(alpha=aug["elastic"], fill=255)], p=0.5))
    ops += [T.Resize((image_size, image_size)), T.ToTensor(), T.Normalize([0.5] * in_chans, [0.5] * in_chans)]
    return T.Compose(ops)


class SiameseMethod(FewShotMethod):
    """Wrap a trained EmbeddingNet for evaluation."""

    def __init__(self, net: EmbeddingNet, device: torch.device, image_size: int, in_chans: int = 1,
                 batch_size: int = 128, name: str = "siamese"):
        self.net, self.device, self.batch_size, self.name = net.eval().to(device), device, batch_size, name
        self.tf = make_transforms(image_size, in_chans, train=False)

    @torch.no_grad()
    def embed(self, images: Sequence[Image.Image]) -> torch.Tensor:
        outs = []
        for i in range(0, len(images), self.batch_size):
            x = torch.stack([self.tf(im) for im in images[i:i + self.batch_size]]).to(self.device)
            outs.append(self.net(x).float().cpu())
        return torch.cat(outs)

    @classmethod
    def from_checkpoint(cls, path: str | Path, device: torch.device, name: str | None = None):
        ckpt = torch.load(path, map_location="cpu", weights_only=False)
        m = ckpt["config"]["model"]
        net = EmbeddingNet(m.get("backbone", "resnet18"), pretrained=False, embed_dim=m.get("embed_dim", 128),
                           in_chans=m.get("in_chans", 1), hidden_dim=m.get("hidden_dim", 512))
        net.load_state_dict(ckpt["model"])
        return cls(net, device, m.get("image_size", 105), m.get("in_chans", 1),
                   name=name or Path(path).parent.name)
