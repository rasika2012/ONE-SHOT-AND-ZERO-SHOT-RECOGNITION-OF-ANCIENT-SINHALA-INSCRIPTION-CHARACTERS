import csv

import numpy as np
from PIL import Image

from sinhala_fsl.data.folder import load_folder_dataset
from sinhala_fsl.data.templates import load_template_set
from sinhala_fsl.models.siamese import EmbeddingNet
from sinhala_fsl.train import PKBatches

from conftest import make_toy


def _write_imgs(tmp_path, n):
    paths = []
    for i in range(n):
        p = tmp_path / f"img{i}.png"
        Image.fromarray(np.full((10, 10), i * 10, np.uint8)).save(p)
        paths.append(p.name)
    return paths


def test_folder_csv(tmp_path):
    paths = _write_imgs(tmp_path, 4)
    with open(tmp_path / "crops.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "class", "era", "source_inscription", "degradation"])
        for i, p in enumerate(paths):
            w.writerow([p, "ka" if i < 2 else "ga", "E1", f"ins{i % 2}", 1])
    ds = load_folder_dataset(tmp_path / "crops.csv")
    assert ds.labels == ["ka", "ka", "ga", "ga"]
    assert ds.groups == ["ins0", "ins1", "ins0", "ins1"]
    assert ds.load(3).size == (10, 10) and ds.meta[0]["era"] == "E1"


def test_imagefolder(tmp_path):
    for c in ("a", "b"):
        (tmp_path / c).mkdir()
        Image.new("L", (5, 5)).save(tmp_path / c / "x.png")
    ds = load_folder_dataset(root=tmp_path)
    assert ds.classes == ["a", "b"]


def test_templates(tmp_path):
    paths = _write_imgs(tmp_path, 3)
    with open(tmp_path / "t.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "letter", "era"])
        w.writerows([[paths[0], "ka", "E1"], [paths[1], "ka", "E2"], [paths[2], "ga", "E1"]])
    assert load_template_set(tmp_path / "t.csv").labels == ["ka", "ka", "ga"]
    assert load_template_set(tmp_path / "t.csv", era="E1").labels == ["ka", "ga"]


def test_pk_batches():
    ds = make_toy(n_classes=10, per_class=5)
    batches = list(PKBatches(ds, P=4, K=3, steps=5))
    assert len(batches) == 5
    for b in batches:
        labs = [ds.labels[i] for i in b]
        assert len(set(labs)) == 4 and all(labs.count(l) == 3 for l in set(labs))


def test_embedding_net_forward():
    import torch
    net = EmbeddingNet("resnet18", pretrained=False, embed_dim=16, in_chans=1, hidden_dim=32).eval()
    z = net(torch.randn(2, 1, 32, 32))
    assert z.shape == (2, 16)
    assert torch.allclose(z.norm(dim=1), torch.ones(2), atol=1e-5)
