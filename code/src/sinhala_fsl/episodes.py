"""N-way K-shot Q-query episode sampling with fixed seeds, saved as JSON so that every
method is evaluated on *identical* episodes.

Episode dict schema::

    {"episode_id": int, "seed": int, "classes": [str]*N,
     "support": [int], "support_labels": [int],   # indices into the support dataset
     "query":   [int], "query_labels":   [int]}   # indices into the query dataset

Label ``j`` refers to ``classes[j]``. For same-domain episodes support and query come
from the same dataset; for cross-domain episodes (e.g. chart templates -> inscription
crops) support indices refer to ``meta["support_dataset"]``.

Group constraints (``group_mode``), using each record's group (e.g. source_inscription):
  * ``None``      - no constraint.
  * ``"class"``   - a query of class c never shares a group with a support item of class c.
  * ``"episode"`` - no query shares a group with *any* support item in the episode.
Records whose group is ``None`` are treated as unique groups.
"""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Sequence

from .data.base import ImageRecords


class EpisodeSamplingError(RuntimeError):
    pass


def _grp(ds: ImageRecords, i: int):
    g = ds.groups[i]
    return ("__idx__", i) if g is None else g


def _sample_one(rng: random.Random, ds: ImageRecords, by_class: dict[str, list[int]],
                eligible: list[str], n_way: int, k_shot: int, q_query: int,
                group_mode: str | None, max_tries: int = 50) -> tuple[list[str], list[list[int]], list[list[int]]]:
    for _ in range(max_tries):
        classes = rng.sample(eligible, n_way)
        sup, qry, ok = [], [], True
        for c in classes:
            idx = by_class[c][:]
            rng.shuffle(idx)
            s = idx[:k_shot]
            sup.append(s)
            rest = idx[k_shot:]
            if group_mode == "class":
                sg = {_grp(ds, i) for i in s}
                rest = [i for i in rest if _grp(ds, i) not in sg]
            qry.append(rest)
        if group_mode == "episode":
            sg = {_grp(ds, i) for s in sup for i in s}
            qry = [[i for i in r if _grp(ds, i) not in sg] for r in qry]
        if any(len(r) < q_query for r in qry):
            ok = False
        if ok:
            return classes, sup, [r[:q_query] for r in qry]
    raise EpisodeSamplingError(
        f"Could not satisfy group_mode={group_mode!r} with {n_way}-way {k_shot}-shot {q_query}-query "
        f"after {max_tries} tries; reduce q_query or relax the constraint.")


def sample_episodes(ds: ImageRecords, n_way: int, k_shot: int, q_query: int, n_episodes: int,
                    seed: int = 0, classes: Sequence[str] | None = None,
                    group_mode: str | None = None) -> list[dict]:
    """Sample episodes from ``ds`` restricted to ``classes`` (e.g. the novel split).

    Each episode ``e`` uses its own RNG seeded with ``seed * 1_000_003 + e`` so episode
    ``e`` is reproducible independently of how many episodes are drawn.
    """
    if group_mode not in (None, "class", "episode"):
        raise ValueError(f"bad group_mode {group_mode}")
    by_class = ds.indices_by_class()
    allowed = set(classes) if classes is not None else set(by_class)
    need = k_shot + q_query
    eligible = sorted(c for c in allowed if c in by_class and len(by_class[c]) >= need)
    if len(eligible) < n_way:
        raise EpisodeSamplingError(f"only {len(eligible)} classes have >= {need} samples; need {n_way}")
    episodes = []
    for e in range(n_episodes):
        ep_seed = seed * 1_000_003 + e
        rng = random.Random(ep_seed)
        cls, sup, qry = _sample_one(rng, ds, by_class, eligible, n_way, k_shot, q_query, group_mode)
        episodes.append({
            "episode_id": e, "seed": ep_seed, "classes": cls,
            "support": [i for s in sup for i in s],
            "support_labels": [j for j, s in enumerate(sup) for _ in s],
            "query": [i for q in qry for i in q],
            "query_labels": [j for j, q in enumerate(qry) for _ in q],
        })
    return episodes


def sample_cross_domain_episodes(support_ds: ImageRecords, query_ds: ImageRecords, n_way: int,
                                 k_shot: int, q_query: int, n_episodes: int, seed: int = 0,
                                 classes: Sequence[str] | None = None) -> list[dict]:
    """Support from a template set (chart/font glyphs), queries from real crops.
    Only classes present in both datasets (with enough samples) are eligible."""
    s_by, q_by = support_ds.indices_by_class(), query_ds.indices_by_class()
    eligible = sorted(c for c in set(s_by) & set(q_by)
                      if len(s_by[c]) >= k_shot and len(q_by[c]) >= q_query
                      and (classes is None or c in set(classes)))
    if len(eligible) < n_way:
        raise EpisodeSamplingError(f"only {len(eligible)} shared classes; need {n_way}")
    episodes = []
    for e in range(n_episodes):
        ep_seed = seed * 1_000_003 + e
        rng = random.Random(ep_seed)
        cls = rng.sample(eligible, n_way)
        sup = [rng.sample(s_by[c], k_shot) for c in cls]
        qry = [rng.sample(q_by[c], q_query) for c in cls]
        episodes.append({
            "episode_id": e, "seed": ep_seed, "classes": cls,
            "support": [i for s in sup for i in s],
            "support_labels": [j for j, s in enumerate(sup) for _ in s],
            "query": [i for q in qry for i in q],
            "query_labels": [j for j, q in enumerate(qry) for _ in q],
        })
    return episodes


def save_episodes(path: str | Path, episodes: list[dict], meta: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump({"meta": meta, "episodes": episodes}, f)


def load_episodes(path: str | Path) -> tuple[list[dict], dict]:
    with open(path) as f:
        obj = json.load(f)
    return obj["episodes"], obj["meta"]
