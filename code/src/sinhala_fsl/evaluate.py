"""Evaluate a few-shot method over saved episodes.

Every unique image referenced by the episodes is embedded exactly once (cache), then
each episode is scored. Output: mean accuracy with 95% CI over episodes, top-k
accuracy, and per-episode predictions + per-query correctness (for McNemar).
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Sequence

import torch
from tqdm import tqdm

from .data.base import ImageRecords
from .models.base import FewShotMethod
from .stats import mean_ci95


def embed_indices(method: FewShotMethod, ds: ImageRecords, indices: Sequence[int],
                  chunk: int = 512, progress: bool = True) -> dict[int, torch.Tensor]:
    uniq = sorted(set(int(i) for i in indices))
    out: dict[int, torch.Tensor] = {}
    it = range(0, len(uniq), chunk)
    for s in tqdm(it, desc=f"embed[{method.name}]", disable=not progress):
        idx = uniq[s:s + chunk]
        emb = method.embed([ds.load(i) for i in idx])
        for i, e in zip(idx, emb):
            out[i] = e
    return out


def evaluate_episodes(method: FewShotMethod, query_ds: ImageRecords, episodes: list[dict],
                      support_ds: ImageRecords | None = None, topk: Sequence[int] = (1, 5),
                      progress: bool = True, cache: dict[int, torch.Tensor] | None = None) -> dict:
    """``cache`` (same-domain only): optional dict idx->embedding shared across calls,
    e.g. to embed once and evaluate several N-way/K-shot settings."""
    support_ds = support_ds or query_ds
    same = support_ds is query_ds
    t0 = time.time()
    q_idx = [i for ep in episodes for i in ep["query"]]
    s_idx = [i for ep in episodes for i in ep["support"]]
    if same:
        cache = {} if cache is None else cache
        missing = [i for i in q_idx + s_idx if i not in cache]
        cache.update(embed_indices(method, query_ds, missing, progress=progress) if missing else {})
        cache_q = cache_s = cache
    else:
        cache_q = embed_indices(method, query_ds, q_idx, progress=progress)
        cache_s = embed_indices(method, support_ds, s_idx, progress=progress)
    t_embed = time.time() - t0

    per_ep, accs = [], {k: [] for k in topk}
    for ep in episodes:
        n_way = len(ep["classes"])
        S = torch.stack([cache_s[i] for i in ep["support"]])
        Q = torch.stack([cache_q[i] for i in ep["query"]])
        sl = torch.tensor(ep["support_labels"])
        ql = torch.tensor(ep["query_labels"])
        scores = method.score(S, sl, Q, n_way)
        ranked = scores.argsort(dim=1, descending=True)
        pred = ranked[:, 0]
        for k in topk:
            kk = min(k, n_way)
            hit = (ranked[:, :kk] == ql[:, None]).any(dim=1).float().mean().item()
            accs[k].append(hit)
        per_ep.append({"episode_id": ep["episode_id"], "pred": pred.tolist(),
                       "correct": (pred == ql).int().tolist(), "acc": float((pred == ql).float().mean())})
    summary = {"method": method.name, "n_episodes": len(episodes),
               "embed_seconds": round(t_embed, 2), "total_seconds": round(time.time() - t0, 2)}
    for k in topk:
        m, ci = mean_ci95(accs[k])
        summary[f"top{k}_mean"], summary[f"top{k}_ci95"] = m, ci
    summary["acc_mean"], summary["acc_ci95"] = summary["top1_mean"], summary["top1_ci95"]
    return {"summary": summary, "episodes": per_ep}


def save_results(result: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(result, f)


def flat_correct(result: dict) -> list[int]:
    """Per-query correctness flattened in episode order (input to stats.mcnemar)."""
    return [c for ep in result["episodes"] for c in ep["correct"]]
