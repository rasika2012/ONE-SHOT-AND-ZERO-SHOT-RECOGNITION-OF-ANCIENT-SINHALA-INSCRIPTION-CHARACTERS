#!/usr/bin/env python
"""Train a Siamese / embedding network from a YAML config.

  python scripts/train_siamese.py --config configs/siamese_contrastive_omniglot.yaml
  python scripts/train_siamese.py --config configs/siamese_triplet_omniglot.yaml --set optim.epochs=1
Then evaluate on the shared episodes:
  python scripts/eval_baselines.py --methods "" --siamese-ckpt ../experiments/<run>/best.pt
"""
from __future__ import annotations

import argparse

import yaml

from sinhala_fsl.train import load_config, train


def apply_override(cfg: dict, item: str) -> None:
    key, val = item.split("=", 1)
    *path, last = key.split(".")
    d = cfg
    for k in path:
        d = d.setdefault(k, {})
    d[last] = yaml.safe_load(val)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--set", nargs="*", default=[], help="overrides like optim.epochs=2 loss.margin=0.5")
    a = p.parse_args()
    cfg = load_config(a.config)
    for item in a.set:
        apply_override(cfg, item)
    out = train(cfg)
    print(f"checkpoints -> {out}")


if __name__ == "__main__":
    main()
