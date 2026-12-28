"""Train the Siamese / embedding network on base classes.

Batches are P classes x K samples (PK sampling) so that contrastive pairs, semi-hard
triplets and ArcFace all work from the same loader. A slice of the base classes is
held out for episodic validation (never the novel/test classes). Checkpoints and logs
go to ``../experiments/<run_name>/`` relative to the repo root (code/).
"""
from __future__ import annotations

import copy
import json
import random
import time
from pathlib import Path

import torch
import yaml

from .data.base import ImageRecords, split_classes
from .data.registry import load_split
from .episodes import sample_episodes
from .evaluate import evaluate_episodes
from .losses import build_loss
from .models.siamese import EmbeddingNet, SiameseMethod, make_transforms
from .utils import EXPERIMENTS_DIR, get_device, set_seed

DEFAULTS = {
    "run_name": "siamese_debug", "seed": 0, "device": "auto",
    "data": {"name": "omniglot", "val_class_fraction": 0.1},
    "model": {"backbone": "resnet18", "pretrained": True, "embed_dim": 128, "hidden_dim": 512,
              "in_chans": 1, "image_size": 105},
    "loss": {"name": "contrastive", "margin": 1.0},
    "sampler": {"classes_per_batch": 16, "samples_per_class": 4},
    "optim": {"lr": 3e-4, "weight_decay": 1e-4, "epochs": 5, "steps_per_epoch": 100},
    "augment": {"rotation": 10, "elastic": 0},
    "val": {"n_way": 5, "k_shot": 1, "q_query": 5, "episodes": 100},
}


def merge(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    for k, v in (b or {}).items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(path: str | Path) -> dict:
    with open(path) as f:
        return merge(DEFAULTS, yaml.safe_load(f) or {})


class PKBatches:
    """Yields lists of dataset indices: P random classes x K samples each."""

    def __init__(self, ds: ImageRecords, P: int, K: int, steps: int, seed: int = 0):
        self.by_class = {c: i for c, i in ds.indices_by_class().items() if len(i) >= 2}
        self.classes = sorted(self.by_class)
        self.P, self.K, self.steps = min(P, len(self.classes)), K, steps
        self.rng = random.Random(seed)

    def __iter__(self):
        for _ in range(self.steps):
            batch = []
            for c in self.rng.sample(self.classes, self.P):
                pool = self.by_class[c]
                batch += self.rng.sample(pool, self.K) if len(pool) >= self.K else self.rng.choices(pool, k=self.K)
            yield batch

    def __len__(self):
        return self.steps


def train(cfg: dict) -> Path:
    cfg = merge(DEFAULTS, cfg)
    set_seed(cfg["seed"])
    device = get_device(cfg["device"])
    out_dir = Path(cfg.get("out_dir") or EXPERIMENTS_DIR / cfg["run_name"])
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "config.yaml", "w") as f:
        yaml.safe_dump(cfg, f)

    base = load_split(cfg["data"], "base")
    train_cls, val_cls = split_classes(base.classes, cfg["data"]["val_class_fraction"], seed=cfg["seed"])
    train_ds = base.subset_classes(train_cls, name="train")
    val_ds = base.subset_classes(val_cls, name="val")
    v = cfg["val"]
    val_eps = sample_episodes(val_ds, v["n_way"], v["k_shot"], v["q_query"], v["episodes"], seed=cfg["seed"],
                              group_mode=v.get("group_mode"))

    m = cfg["model"]
    net = EmbeddingNet(m["backbone"], m["pretrained"], m["embed_dim"], m["in_chans"], m["hidden_dim"]).to(device)
    label_ids = {c: i for i, c in enumerate(train_cls)}
    loss_cfg = {k: v for k, v in cfg["loss"].items() if k != "name"}
    loss_fn, extra = build_loss(cfg["loss"]["name"], m["embed_dim"], len(train_cls), **loss_cfg)
    if isinstance(loss_fn, torch.nn.Module):
        loss_fn.to(device)
    o = cfg["optim"]
    opt = torch.optim.AdamW(list(net.parameters()) + extra, lr=o["lr"], weight_decay=o["weight_decay"])
    total = o["epochs"] * o["steps_per_epoch"]
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=total)
    tf = make_transforms(m["image_size"], m["in_chans"], train=True, aug=cfg["augment"])

    log, best = [], -1.0
    s = cfg["sampler"]
    for epoch in range(o["epochs"]):
        net.train()
        t0, run_loss = time.time(), 0.0
        for batch in PKBatches(train_ds, s["classes_per_batch"], s["samples_per_class"],
                               o["steps_per_epoch"], seed=cfg["seed"] * 1000 + epoch):
            x = torch.stack([tf(train_ds.load(i)) for i in batch]).to(device)
            y = torch.tensor([label_ids[train_ds.labels[i]] for i in batch], device=device)
            loss = loss_fn(net(x), y)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            sched.step()
            run_loss += loss.item()
        method = SiameseMethod(net, device, m["image_size"], m["in_chans"], name=cfg["run_name"])
        res = evaluate_episodes(method, val_ds, val_eps, topk=(1,), progress=False)["summary"]
        entry = {"epoch": epoch, "loss": run_loss / o["steps_per_epoch"], "val_acc": res["acc_mean"],
                 "val_ci95": res["acc_ci95"], "seconds": round(time.time() - t0, 1)}
        log.append(entry)
        print(json.dumps(entry))
        ckpt = {"model": net.state_dict(), "config": cfg, "epoch": epoch, "val_acc": res["acc_mean"]}
        torch.save(ckpt, out_dir / "last.pt")
        if res["acc_mean"] > best:
            best = res["acc_mean"]
            torch.save(ckpt, out_dir / "best.pt")
        with open(out_dir / "train_log.json", "w") as f:
            json.dump(log, f, indent=1)
    return out_dir
