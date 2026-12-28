"""E8 pilot: cross-era one-shot recognition using ONLY the script-evolution chart.

For every ordered pair of eras (S, Q): support = one chart glyph per letter from era S,
query = the chart glyphs of era Q, restricted to the letters attested in both eras.
Each query is classified among *all* shared letters (all-way, not N-way episodes),
by nearest support glyph. This gives an early signal for RQ6: how well each method's
notion of similarity survives centuries of script change.

Caveats (pilot only): one glyph per (letter, era); the chart glyphs are clean redrawings,
not degraded inscription crops; and adjacent-era glyphs may share source inscriptions.

Usage:
  python scripts/pilot_chart_cross_era.py --templates ../data/external/chart_templates/templates.csv \
      --methods template,resnet18,dinov2_s,clip_b32 --out ../experiments/E8_pilot_chart_cross_era
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from scipy import ndimage

from sinhala_fsl.models.frozen import build_frozen
from sinhala_fsl.models.template_matching import TemplateMatching
from sinhala_fsl.utils import get_device

ERAS = ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "P1737", "P1876", "P1891", "F1996"]


def clean_glyph(im: Image.Image, out_size: int = 128, margin: float = 0.12) -> Image.Image:
    """Grayscale -> binarise -> drop small specks (stray superscripts, rules) -> tight crop -> pad to square."""
    g = np.asarray(im.convert("L"), dtype=np.float32)
    ink = g < 128
    lab, n = ndimage.label(ink)
    if n > 1:
        sizes = ndimage.sum(ink, lab, range(1, n + 1))
        keep = sizes >= 0.08 * sizes.max()
        ink = np.isin(lab, np.nonzero(keep)[0] + 1)
    ys, xs = np.nonzero(ink)
    if len(ys) == 0:
        return im.convert("L").resize((out_size, out_size))
    ink = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = ink.shape
    side = int(max(h, w) * (1 + 2 * margin))
    canvas = np.full((side, side), 255, np.uint8)
    y0, x0 = (side - h) // 2, (side - w) // 2
    canvas[y0:y0 + h, x0:x0 + w][ink] = 0
    return Image.fromarray(canvas).resize((out_size, out_size), Image.BILINEAR)


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--templates", required=True)
    ap.add_argument("--methods", default="template,resnet18,dinov2_s")
    ap.add_argument("--out", default="../experiments/E8_pilot_chart_cross_era")
    ap.add_argument("--no-clean", action="store_true")
    a = ap.parse_args()

    csv_path = Path(a.templates)
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    rows = [r for r in rows if r["era"] in ERAS]
    imgs = []
    for r in rows:
        im = Image.open(csv_path.parent / r["path"])
        imgs.append(im.convert("L") if a.no_clean else clean_glyph(im))
    idx = defaultdict(dict)  # era -> letter -> row index (first glyph)
    for i, r in enumerate(rows):
        idx[r["era"]].setdefault(r["letter"], i)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "cleaned_samples").mkdir(exist_ok=True)
    for i in range(0, len(imgs), 40):
        imgs[i].save(out / "cleaned_samples" / f"{i:03d}_{rows[i]['era']}.png")

    device = get_device()
    results = {}
    for mname in [m for m in a.methods.split(",") if m]:
        method = TemplateMatching(size=32) if mname == "template" else build_frozen(mname, device)
        emb = method.embed(imgs)
        emb = torch.nn.functional.normalize(emb, dim=1)
        res = {}
        for S in ERAS:
            for Q in ERAS:
                if S == Q:
                    continue
                letters = sorted(set(idx[S]) & set(idx[Q]))
                if len(letters) < 5:
                    continue
                sup = emb[[idx[S][l] for l in letters]]
                qry = emb[[idx[Q][l] for l in letters]]
                sim = qry @ sup.T
                pred = sim.argmax(1)
                correct = (pred == torch.arange(len(letters))).tolist()
                top5 = (sim.topk(min(5, len(letters)), dim=1).indices == torch.arange(len(letters))[:, None]).any(1)
                k, n = sum(correct), len(letters)
                res[f"{S}->{Q}"] = dict(support=S, query=Q, n_letters=n, acc=k / n, ci=wilson(k, n),
                                        top5=top5.float().mean().item(), chance=1 / n,
                                        correct=dict(zip(letters, correct)))
        results[method.name] = res
        print(f"{method.name}: done ({len(res)} era pairs)")

    json.dump(results, open(out / "results.json", "w"), indent=1, ensure_ascii=False)

    # Matrices (rows = support era, cols = query era), accuracy %
    with open(out / "summary.md", "w") as f:
        f.write("# E8 pilot: cross-era one-shot on chart glyphs only\n\n"
                "Rows = support (template) era; columns = query era. Cells = all-way top-1 accuracy (%) "
                "among the letters shared by both eras (n in brackets on the diagonal-adjacent table below). "
                "Chance is about 1/n (3-4%).\n\n")
        for mname, res in results.items():
            f.write(f"## {mname}\n\n| S \\ Q | " + " | ".join(ERAS) + " |\n|" + "---|" * (len(ERAS) + 1) + "\n")
            for S in ERAS:
                cells = []
                for Q in ERAS:
                    r = res.get(f"{S}->{Q}")
                    cells.append("—" if S == Q else (f"{100 * r['acc']:.0f}" if r else ""))
                f.write(f"| **{S}** | " + " | ".join(cells) + " |\n")
            f.write("\n")
        # Headline settings
        f.write("## Headline settings\n\n| Method | Setting | n letters | Top-1 % (95% Wilson CI) | Top-5 % |\n|---|---|---|---|---|\n")
        heads = [("E2", "E1", "adjacent era (1-3 AD -> 3-1 BC)"), ("E4", "E5", "adjacent era (6-7 -> 8-10 AD)"),
                 ("F1996", "E5", "modern font -> 8-10 AD"), ("F1996", "E1", "modern font -> 3-1 BC"),
                 ("E1", "E5", "earliest -> 8-10 AD")]
        for mname, res in results.items():
            for S, Q, desc in heads:
                r = res.get(f"{S}->{Q}")
                if r:
                    lo, hi = r["ci"]
                    f.write(f"| {mname} | {desc} | {r['n_letters']} | {100 * r['acc']:.1f} ({100 * lo:.0f}-{100 * hi:.0f}) | {100 * r['top5']:.0f} |\n")
    print((out / "summary.md").read_text())


if __name__ == "__main__":
    main()
