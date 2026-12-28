"""Statistics helpers: mean +/- 95% CI, bootstrap CI, McNemar's test."""
from __future__ import annotations

import math
from typing import Sequence

import numpy as np
from scipy import stats as sps


def mean_ci95(values: Sequence[float]) -> tuple[float, float]:
    """Mean and half-width 1.96 * std / sqrt(n) (std with ddof=0, as in the
    few-shot literature, e.g. Snell 2017 / Chen 2019)."""
    v = np.asarray(values, dtype=float)
    if len(v) == 0:
        return float("nan"), float("nan")
    return float(v.mean()), float(1.96 * v.std() / math.sqrt(len(v)))


def bootstrap_ci(values: Sequence[float], n_boot: int = 10_000, alpha: float = 0.05,
                 seed: int = 0, stat=np.mean) -> tuple[float, float, float]:
    """Percentile bootstrap CI; returns (statistic, low, high)."""
    v = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    boots = np.array([stat(v[rng.integers(0, len(v), len(v))]) for _ in range(n_boot)])
    return float(stat(v)), float(np.quantile(boots, alpha / 2)), float(np.quantile(boots, 1 - alpha / 2))


def mcnemar(correct_a: Sequence[bool], correct_b: Sequence[bool], exact: bool | None = None) -> dict:
    """Paired McNemar test on per-query correctness of two methods evaluated on the
    same queries. b = A right & B wrong, c = A wrong & B right. Uses the exact binomial
    test when b + c < 25 (or exact=True), else chi^2 with continuity correction."""
    a = np.asarray(correct_a, dtype=bool)
    b_ = np.asarray(correct_b, dtype=bool)
    assert a.shape == b_.shape
    b = int(np.sum(a & ~b_))
    c = int(np.sum(~a & b_))
    n = b + c
    if exact is None:
        exact = n < 25
    if n == 0:
        return {"b": b, "c": c, "statistic": 0.0, "p_value": 1.0, "exact": exact}
    if exact:
        p = float(sps.binomtest(min(b, c), n, 0.5, alternative="two-sided").pvalue)
        stat = float(min(b, c))
    else:
        stat = (abs(b - c) - 1) ** 2 / n
        p = float(sps.chi2.sf(stat, 1))
    return {"b": b, "c": c, "statistic": float(stat), "p_value": min(p, 1.0), "exact": exact}
