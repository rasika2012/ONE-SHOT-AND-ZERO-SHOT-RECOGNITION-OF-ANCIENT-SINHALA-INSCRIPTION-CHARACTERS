"""Frozen pre-trained feature extractors (timm, optionally open_clip) + nearest prototype.

Registered names (``build_frozen``):
  resnet18   -> timm ``resnet18.tv_in1k``  (ImageNet, torchvision weights)
  resnet50   -> timm ``resnet50.tv_in1k``
  dinov2_s   -> timm ``vit_small_patch14_dinov2.lvd142m`` (CLS token), run at 224 px
  dinov2_b   -> timm ``vit_base_patch14_dinov2.lvd142m``
  clip_b32   -> open_clip ``ViT-B-32`` / ``openai`` (skipped if open_clip missing)
"""
from __future__ import annotations

from typing import Sequence

import torch
from PIL import Image
from torchvision import transforms as T

from .base import FewShotMethod, to_rgb

TIMM_MODELS = {
    "resnet18": ("resnet18.tv_in1k", {}),
    "resnet50": ("resnet50.tv_in1k", {}),
    "dinov2_s": ("vit_small_patch14_dinov2.lvd142m", {"img_size": 224}),
    "dinov2_b": ("vit_base_patch14_dinov2.lvd142m", {"img_size": 224}),
}
CLIP_MODELS = {"clip_b32": ("ViT-B-32", "openai"), "clip_l14": ("ViT-L-14", "openai")}


class TimmFrozen(FewShotMethod):
    def __init__(self, timm_name: str, device: torch.device, image_size: int = 224,
                 batch_size: int = 64, create_kwargs: dict | None = None, name: str | None = None):
        import timm

        self.name = name or timm_name
        self.device, self.batch_size = device, batch_size
        self.model = timm.create_model(timm_name, pretrained=True, num_classes=0, **(create_kwargs or {}))
        self.model.eval().to(device)
        cfg = self.model.pretrained_cfg
        self.tf = T.Compose([
            T.Resize((image_size, image_size), interpolation=T.InterpolationMode.BICUBIC),
            T.ToTensor(),
            T.Normalize(cfg.get("mean", (0.485, 0.456, 0.406)), cfg.get("std", (0.229, 0.224, 0.225))),
        ])

    @torch.no_grad()
    def embed(self, images: Sequence[Image.Image]) -> torch.Tensor:
        outs = []
        for i in range(0, len(images), self.batch_size):
            x = torch.stack([self.tf(to_rgb(im)) for im in images[i:i + self.batch_size]]).to(self.device)
            outs.append(self.model(x).float().cpu())
        return torch.cat(outs)


class OpenClipFrozen(FewShotMethod):
    def __init__(self, arch: str, pretrained: str, device: torch.device, batch_size: int = 64,
                 name: str | None = None):
        import open_clip  # noqa: optional dependency

        self.name = name or f"clip_{arch}"
        self.device, self.batch_size = device, batch_size
        self.model, _, self.tf = open_clip.create_model_and_transforms(arch, pretrained=pretrained)
        self.model.eval().to(device)

    @torch.no_grad()
    def embed(self, images):
        outs = []
        for i in range(0, len(images), self.batch_size):
            x = torch.stack([self.tf(to_rgb(im)) for im in images[i:i + self.batch_size]]).to(self.device)
            outs.append(self.model.encode_image(x).float().cpu())
        return torch.cat(outs)


def clip_available() -> bool:
    try:
        import open_clip  # noqa: F401
        return True
    except Exception:
        return False


def build_frozen(name: str, device: torch.device, **kw) -> FewShotMethod:
    if name in TIMM_MODELS:
        timm_name, ckw = TIMM_MODELS[name]
        return TimmFrozen(timm_name, device, create_kwargs=ckw, name=name, **kw)
    if name in CLIP_MODELS:
        if not clip_available():
            raise ImportError("open_clip_torch is not installed; `pip install open_clip_torch`")
        arch, pre = CLIP_MODELS[name]
        return OpenClipFrozen(arch, pre, device, name=name, **kw)
    raise ValueError(f"unknown frozen model {name}; choose from {list(TIMM_MODELS) + list(CLIP_MODELS)}")
