import numpy as np
import pytest
from PIL import Image

from sinhala_fsl.data.base import ImageRecords


def make_toy(n_classes=10, per_class=8, groups_per_class=None, size=16, seed=0):
    """Synthetic dataset: each class is a fixed random pattern + noise. Groups (optional)
    simulate source inscriptions: sample j of a class belongs to group j % groups_per_class."""
    rng = np.random.default_rng(seed)
    protos = rng.integers(0, 256, size=(n_classes, size, size))
    labels, groups, imgs = [], [], []
    for c in range(n_classes):
        for j in range(per_class):
            labels.append(f"c{c}")
            groups.append(f"c{c}_ins{j % groups_per_class}" if groups_per_class else None)
            noise = rng.normal(0, 20, size=(size, size))
            imgs.append(np.clip(protos[c] + noise, 0, 255).astype(np.uint8))
    return ImageRecords(labels, lambda i: Image.fromarray(imgs[i], mode="L"), groups, name="toy")


@pytest.fixture
def toy():
    return make_toy()
