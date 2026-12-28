#!/usr/bin/env python
"""E1 baselines: template matching + frozen backbones (+ optional trained Siamese
checkpoints) on identical saved episodes.

Example (quick):
  python scripts/eval_baselines.py --episodes 100 --settings 5w1s --methods template,resnet18,dinov2_s
Full protocol:
  python scripts/eval_baselines.py --episodes 600 --settings 5w1s,5w5s,20w1s,20w5s
Outputs: ../experiments/<out-name>/<method>__<setting>.json (per-episode predictions)
         and summary.csv / summary.md.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import time
from pathlib import Path

from sinhala_fsl.data.registry import load_split
from sinhala_fsl.episodes import load_episodes, sample_episodes, save_episodes
from sinhala_fsl.evaluate import evaluate_episodes, save_results
from sinhala_fsl.models.frozen import CLIP_MODELS, build_frozen, clip_available
from sinhala_fsl.models.siamese import SiameseMethod
from sinhala_fsl.models.template_matching import TemplateMatching
from sinhala_fsl.utils import EXPERIMENTS_DIR, REPO_ROOT, get_device


def parse_setting(s: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)w(\d+)s", s)
    if not m:
        raise ValueError(f"bad setting {s}; use e.g. 5w1s")
    return int(m.group(1)), int(m.group(2))


def get_episodes(ds, dataset, n, k, q, n_ep, seed):
    path = REPO_ROOT / "episodes" / f"{dataset}_novel_{n}w{k}s{q}q_{n_ep}ep_seed{seed}.json"
    if path.exists():
        eps, meta = load_episodes(path)
        if meta.get("query_fingerprint") != ds.fingerprint():
            raise RuntimeError(f"{path} was made for a different dataset version")
        return eps, path
    eps = sample_episodes(ds, n, k, q, n_ep, seed)
    save_episodes(path, eps, {"dataset": dataset, "split": "novel", "n_way": n, "k_shot": k,
                              "q_query": q, "seed": seed, "query_fingerprint": ds.fingerprint()})
    return eps, path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="omniglot", choices=["omniglot", "folder"])
    p.add_argument("--csv"), p.add_argument("--novel-fraction", type=float, default=0.3)
    p.add_argument("--settings", default="5w1s,5w5s,20w1s")
    p.add_argument("--episodes", type=int, default=600)
    p.add_argument("--q-query", type=int, default=15)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--methods", default="template,resnet18,dinov2_s",
                   help="comma list of: template, resnet18, resnet50, dinov2_s, dinov2_b, clip_b32, clip_l14")
    p.add_argument("--siamese-ckpt", nargs="*", default=[], help="trained checkpoints to include")
    p.add_argument("--device", default="auto")
    p.add_argument("--batch-size", type=int, default=64)
    p.add_argument("--out-name", default=None)
    a = p.parse_args()

    device = get_device(a.device)
    print(f"device: {device}")
    ds = load_split({"name": a.dataset, "csv": a.csv, "novel_fraction": a.novel_fraction}, "novel")
    print(f"novel set: {len(ds)} images, {len(ds.classes)} classes")
    settings = [parse_setting(s) for s in a.settings.split(",")]
    episode_sets = {}
    for n, k in settings:
        eps, path = get_episodes(ds, a.dataset, n, k, a.q_query, a.episodes, a.seed)
        episode_sets[(n, k)] = eps
        print(f"episodes {n}w{k}s: {path.name}")

    out_dir = EXPERIMENTS_DIR / (a.out_name or f"E1_baselines_{a.dataset}")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    names = [m.strip() for m in a.methods.split(",") if m.strip()] + [f"ckpt:{c}" for c in a.siamese_ckpt]
    for name in names:
        t0 = time.time()
        try:
            if name == "template":
                method = TemplateMatching(size=32, aggregate="max")
            elif name.startswith("ckpt:"):
                method = SiameseMethod.from_checkpoint(name[5:], device)
            elif name in CLIP_MODELS and not clip_available():
                print(f"[skip] {name}: open_clip_torch not installed")
                continue
            else:
                method = build_frozen(name, device, batch_size=a.batch_size)
        except Exception as e:
            print(f"[skip] {name}: failed to build ({type(e).__name__}: {e})")
            continue
        cache: dict = {}
        for (n, k), eps in episode_sets.items():
            res = evaluate_episodes(method, ds, eps, topk=(1, 5), cache=cache)
            setting = f"{n}w{k}s"
            res["summary"] |= {"setting": setting, "dataset": a.dataset, "q_query": a.q_query,
                               "seed": a.seed, "device": str(device)}
            save_results(res, out_dir / f"{method.name}__{setting}.json")
            s = res["summary"]
            print(f"{method.name:28s} {setting:6s} acc={100*s['acc_mean']:.2f} +/- {100*s['acc_ci95']:.2f}"
                  f"  top5={100*s['top5_mean']:.2f}  ({s['n_episodes']} ep)")
            rows.append(s)
        print(f"  [{method.name}] wall time {time.time() - t0:.1f}s")

    keys = ["method", "setting", "n_episodes", "acc_mean", "acc_ci95", "top5_mean", "top5_ci95",
            "embed_seconds", "total_seconds", "device"]
    with open(out_dir / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(out_dir / "summary.md", "w") as f:
        f.write("| Method | Setting | Episodes | Acc (%) ± 95% CI | Top-5 (%) |\n|---|---|---|---|---|\n")
        for s in rows:
            f.write(f"| {s['method']} | {s['setting']} | {s['n_episodes']} | {100*s['acc_mean']:.2f} ± "
                    f"{100*s['acc_ci95']:.2f} | {100*s['top5_mean']:.2f} |\n")
    print(f"results -> {out_dir}")


if __name__ == "__main__":
    main()
