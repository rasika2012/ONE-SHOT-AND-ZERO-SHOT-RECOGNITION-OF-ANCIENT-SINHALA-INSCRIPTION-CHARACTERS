#!/usr/bin/env python
"""Sample and save fixed evaluation episodes (shared by all methods).

Examples:
  python scripts/make_episodes.py --dataset omniglot --n-way 5 --k-shot 1 --episodes 600
  python scripts/make_episodes.py --dataset folder --csv ../data/processed/crops.csv \
      --split novel --n-way 5 --k-shot 1 --q-query 5 --group-mode class
  # chart-template one-shot (support = templates, query = crops):
  python scripts/make_episodes.py --dataset folder --csv crops.csv --template-csv charts.csv \
      --split all --n-way 5 --k-shot 1 --q-query 5
"""
from __future__ import annotations

import argparse
from pathlib import Path

from sinhala_fsl.data.registry import load_split
from sinhala_fsl.data.templates import load_template_set
from sinhala_fsl.episodes import sample_cross_domain_episodes, sample_episodes, save_episodes
from sinhala_fsl.utils import REPO_ROOT


def default_name(a) -> str:
    tag = "x_templates" if a.template_csv else ""
    g = f"_g{a.group_mode}" if a.group_mode else ""
    return f"{a.dataset}{tag}_{a.split}_{a.n_way}w{a.k_shot}s{a.q_query}q_{a.episodes}ep_seed{a.seed}{g}.json"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="omniglot", choices=["omniglot", "folder"])
    p.add_argument("--csv"), p.add_argument("--root")
    p.add_argument("--novel-fraction", type=float, default=0.3)
    p.add_argument("--split", default="novel", choices=["base", "novel", "all"])
    p.add_argument("--n-way", type=int, default=5)
    p.add_argument("--k-shot", type=int, default=1)
    p.add_argument("--q-query", type=int, default=15)
    p.add_argument("--episodes", type=int, default=600)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--group-mode", choices=["class", "episode"], default=None)
    p.add_argument("--template-csv", help="support set from a template CSV (path,letter,era)")
    p.add_argument("--template-era", default=None)
    p.add_argument("--out", default=None)
    a = p.parse_args()

    data_cfg = {"name": a.dataset, "csv": a.csv, "root": a.root, "novel_fraction": a.novel_fraction}
    ds = load_split(data_cfg, a.split)
    meta = {"dataset": a.dataset, "split": a.split, "n_way": a.n_way, "k_shot": a.k_shot,
            "q_query": a.q_query, "seed": a.seed, "group_mode": a.group_mode,
            "query_fingerprint": ds.fingerprint(), "data_cfg": data_cfg}
    if a.template_csv:
        tpl = load_template_set(a.template_csv, era=a.template_era)
        eps = sample_cross_domain_episodes(tpl, ds, a.n_way, a.k_shot, a.q_query, a.episodes, a.seed)
        meta |= {"support_dataset": {"template_csv": a.template_csv, "era": a.template_era},
                 "support_fingerprint": tpl.fingerprint()}
    else:
        eps = sample_episodes(ds, a.n_way, a.k_shot, a.q_query, a.episodes, a.seed, group_mode=a.group_mode)
    out = Path(a.out) if a.out else REPO_ROOT / "episodes" / default_name(a)
    save_episodes(out, eps, meta)
    print(f"saved {len(eps)} episodes -> {out}")


if __name__ == "__main__":
    main()
