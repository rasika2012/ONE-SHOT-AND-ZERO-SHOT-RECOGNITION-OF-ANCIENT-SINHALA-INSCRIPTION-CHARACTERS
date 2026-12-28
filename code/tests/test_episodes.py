import pytest

from sinhala_fsl.data.base import split_classes
from sinhala_fsl.episodes import (EpisodeSamplingError, load_episodes, sample_cross_domain_episodes,
                                  sample_episodes, save_episodes)

from conftest import make_toy


def test_episode_shapes_and_labels(toy):
    eps = sample_episodes(toy, n_way=5, k_shot=2, q_query=3, n_episodes=20, seed=1)
    assert len(eps) == 20
    for ep in eps:
        assert len(set(ep["classes"])) == 5
        assert len(ep["support"]) == 10 and len(ep["query"]) == 15
        # support and query are disjoint images
        assert not set(ep["support"]) & set(ep["query"])
        # labels match the true class of each index
        for idx, lab in zip(ep["support"] + ep["query"], ep["support_labels"] + ep["query_labels"]):
            assert toy.labels[idx] == ep["classes"][lab]
        assert sorted(ep["support_labels"]) == sorted([j for j in range(5) for _ in range(2)])


def test_determinism_and_prefix_stability(toy):
    a = sample_episodes(toy, 5, 1, 3, 10, seed=7)
    b = sample_episodes(toy, 5, 1, 3, 10, seed=7)
    c = sample_episodes(toy, 5, 1, 3, 5, seed=7)
    d = sample_episodes(toy, 5, 1, 3, 10, seed=8)
    assert a == b
    assert a[:5] == c          # episode e does not depend on total count
    assert a != d


def test_base_novel_split_no_overlap(toy):
    base, novel = split_classes(toy.classes, 0.4, seed=0)
    assert not set(base) & set(novel)
    assert sorted(base + novel) == toy.classes
    eps = sample_episodes(toy, 3, 1, 2, 30, seed=0, classes=novel)
    for ep in eps:
        assert set(ep["classes"]) <= set(novel)
        assert not set(ep["classes"]) & set(base)


@pytest.mark.parametrize("mode", ["class", "episode"])
def test_group_constraint(mode):
    ds = make_toy(n_classes=6, per_class=12, groups_per_class=4)
    eps = sample_episodes(ds, 5, 1, 3, 50, seed=0, group_mode=mode)
    for ep in eps:
        if mode == "episode":
            sg = {ds.groups[i] for i in ep["support"]}
            assert not sg & {ds.groups[i] for i in ep["query"]}
        else:
            for j in range(5):
                sg = {ds.groups[i] for i, l in zip(ep["support"], ep["support_labels"]) if l == j}
                qg = {ds.groups[i] for i, l in zip(ep["query"], ep["query_labels"]) if l == j}
                assert not sg & qg


def test_group_constraint_actually_binds():
    """Without the constraint, leakage happens; with it, it never does."""
    ds = make_toy(n_classes=6, per_class=8, groups_per_class=2)
    leak = 0
    for ep in sample_episodes(ds, 5, 1, 3, 50, seed=0):
        sg = {ds.groups[i] for i in ep["support"]}
        leak += any(ds.groups[i] in sg for i in ep["query"])
    assert leak > 0


def test_group_constraint_infeasible_raises():
    ds = make_toy(n_classes=5, per_class=4, groups_per_class=1)  # every sample same group per class
    with pytest.raises(EpisodeSamplingError):
        sample_episodes(ds, 5, 1, 2, 3, seed=0, group_mode="class")


def test_too_few_classes_raises(toy):
    with pytest.raises(EpisodeSamplingError):
        sample_episodes(toy, 11, 1, 1, 1)


def test_save_load_roundtrip(toy, tmp_path):
    eps = sample_episodes(toy, 5, 1, 3, 4, seed=0)
    save_episodes(tmp_path / "e.json", eps, {"fp": toy.fingerprint()})
    eps2, meta = load_episodes(tmp_path / "e.json")
    assert eps2 == eps and meta["fp"] == toy.fingerprint()


def test_cross_domain(toy):
    tpl = make_toy(n_classes=6, per_class=1, seed=3)   # one template per class, classes c0..c5
    eps = sample_cross_domain_episodes(tpl, toy, 5, 1, 4, 10, seed=0)
    for ep in eps:
        assert set(ep["classes"]) <= set(tpl.classes)
        for i, l in zip(ep["support"], ep["support_labels"]):
            assert tpl.labels[i] == ep["classes"][l]
        for i, l in zip(ep["query"], ep["query_labels"]):
            assert toy.labels[i] == ep["classes"][l]
