import torch

from sinhala_fsl.losses import ArcFaceLoss, build_loss, contrastive_loss, triplet_loss_semihard


def _toy_batch(seed=0, P=4, K=4, D=16):
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(P * K, 8, generator=g)
    y = torch.arange(P).repeat_interleave(K)
    return x, y


def _train(loss_name, steps=60, **kw):
    torch.manual_seed(0)
    x, y = _toy_batch()
    net = torch.nn.Sequential(torch.nn.Linear(8, 32), torch.nn.ReLU(), torch.nn.Linear(32, 16))
    loss_fn, extra = build_loss(loss_name, 16, num_classes=4, **kw)
    opt = torch.optim.Adam(list(net.parameters()) + extra, lr=1e-2)
    losses = []
    for _ in range(steps):
        z = torch.nn.functional.normalize(net(x), dim=1)
        loss = loss_fn(z, y)
        opt.zero_grad(); loss.backward(); opt.step()
        losses.append(loss.item())
    return losses


def test_contrastive_decreases():
    l = _train("contrastive", margin=1.0)
    assert l[-1] < 0.5 * l[0]


def test_triplet_decreases():
    l = _train("triplet", margin=0.5)
    assert l[-1] < 0.5 * l[0] + 1e-6


def test_arcface_decreases():
    l = _train("arcface", scale=16.0, margin=0.3)
    assert l[-1] < 0.5 * l[0]


def test_contrastive_values():
    z = torch.tensor([[0.0, 0.0], [0.0, 0.0], [3.0, 0.0]])
    y = torch.tensor([0, 0, 1])
    # positive pair distance 0; negatives at distance 3 > margin 1 -> loss 0
    assert contrastive_loss(z, y, margin=1.0).item() < 1e-6
    # margin 4 -> neg term (4-3)^2 = 1
    assert abs(contrastive_loss(z, y, margin=4.0).item() - 1.0) < 1e-5


def test_triplet_zero_when_separated():
    z = torch.tensor([[0.0, 0.0], [0.1, 0.0], [5.0, 0.0], [5.1, 0.0]])
    y = torch.tensor([0, 0, 1, 1])
    assert triplet_loss_semihard(z, y, margin=0.2).item() == 0.0


def test_losses_finite_with_duplicates():
    z = torch.zeros(6, 4, requires_grad=True)
    y = torch.tensor([0, 0, 1, 1, 2, 2])
    for f in (lambda: contrastive_loss(z, y), lambda: triplet_loss_semihard(z, y)):
        loss = f()
        loss.backward()
        assert torch.isfinite(loss) and torch.isfinite(z.grad).all()


def test_arcface_shape():
    m = ArcFaceLoss(8, 5)
    assert m(torch.randn(10, 8), torch.randint(0, 5, (10,))).ndim == 0
