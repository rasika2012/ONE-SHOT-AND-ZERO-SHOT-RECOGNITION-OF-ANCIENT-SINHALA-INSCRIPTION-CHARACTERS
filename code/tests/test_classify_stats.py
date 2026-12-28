import math

import numpy as np
import torch

from sinhala_fsl.classify import predict, prototype_scores, prototypes
from sinhala_fsl.evaluate import evaluate_episodes, flat_correct
from sinhala_fsl.episodes import sample_episodes
from sinhala_fsl.models.template_matching import TemplateMatching
from sinhala_fsl.stats import bootstrap_ci, mcnemar, mean_ci95


def _separable(n_way=5, k=3, q=10, D=32, seed=0):
    g = torch.Generator().manual_seed(seed)
    centers = torch.randn(n_way, D, generator=g) * 5
    sl = torch.arange(n_way).repeat_interleave(k)
    ql = torch.arange(n_way).repeat_interleave(q)
    S = centers[sl] + 0.3 * torch.randn(len(sl), D, generator=g)
    Q = centers[ql] + 0.3 * torch.randn(len(ql), D, generator=g)
    return S, sl, Q, ql


def test_prototypes_mean():
    S = torch.tensor([[1.0, 0], [3.0, 0], [0, 2.0]])
    p = prototypes(S, torch.tensor([0, 0, 1]), 2)
    assert torch.allclose(p, torch.tensor([[2.0, 0], [0, 2.0]]))


def test_prototype_classifier_separable():
    S, sl, Q, ql = _separable()
    for metric in ("cosine", "l2"):
        assert (predict(S, sl, Q, 5, metric) == ql).float().mean().item() == 1.0
        assert prototype_scores(S, sl, Q, 5, metric).shape == (50, 5)


def test_mean_ci95():
    v = [0.0, 1.0] * 50
    m, ci = mean_ci95(v)
    assert m == 0.5
    assert math.isclose(ci, 1.96 * 0.5 / 10)


def test_bootstrap_ci_contains_mean():
    v = np.random.default_rng(0).normal(0.7, 0.1, 200)
    m, lo, hi = bootstrap_ci(v, n_boot=2000)
    assert lo < m < hi and hi - lo < 0.05


def test_mcnemar():
    a = [1] * 30 + [0] * 10 + [1] * 50
    b = [0] * 30 + [1] * 10 + [1] * 50
    r = mcnemar(a, b)
    assert r["b"] == 30 and r["c"] == 10 and not r["exact"]
    assert math.isclose(r["statistic"], (20 - 1) ** 2 / 40)
    assert r["p_value"] < 0.01
    assert mcnemar(a, a)["p_value"] == 1.0
    r2 = mcnemar([1, 1, 1, 0], [0, 0, 0, 1])
    assert r2["exact"] and 0 < r2["p_value"] <= 1


def test_evaluate_template_matching_on_toy(toy):
    eps = sample_episodes(toy, 5, 1, 3, 20, seed=0)
    res = evaluate_episodes(TemplateMatching(size=16), toy, eps, topk=(1, 5), progress=False)
    s = res["summary"]
    assert s["acc_mean"] > 0.9            # toy classes are easily separable in pixel space
    assert s["top5_mean"] == 1.0           # 5-way top-5 is always correct
    assert len(flat_correct(res)) == 20 * 15
