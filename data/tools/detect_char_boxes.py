"""Propose character boxes on estampage plates (white letters on a dark stone impression).

Pipeline: grayscale -> find the dark impression region (large dark blob) -> inside it,
adaptive threshold for bright strokes -> morphological clean-up -> connected components
-> size/aspect filters -> merge fragments that overlap or nearly touch horizontally.
Boxes are only *proposals*: the annotator deletes false ones and fixes the rest in VIA.

Usage (prototype):
  python detect_char_boxes.py <plate.jpg> [--out preview.png] [--json boxes.json]
"""
import argparse
import json

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


def impression_mask(g):
    """Large dark region = the estampage."""
    dark = ndimage.uniform_filter((g < 110).astype(np.float32), size=41) > 0.45
    lab, n = ndimage.label(dark)
    if n == 0:
        return np.ones_like(g, bool)
    sizes = ndimage.sum(dark, lab, range(1, n + 1))
    keep = np.isin(lab, np.nonzero(sizes >= 0.15 * sizes.max())[0] + 1)
    return ndimage.binary_fill_holes(ndimage.binary_closing(keep, iterations=15))


def detect(path, min_h_frac=0.008, max_h_frac=0.032):
    g = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    H, W = g.shape
    mask = impression_mask(g)
    inner = ndimage.binary_erosion(mask, iterations=12)
    # Bright strokes relative to local background
    local = ndimage.uniform_filter(g, size=61)
    strokes = (g > local + 28) & inner
    strokes = ndimage.binary_opening(strokes, iterations=1)
    strokes = ndimage.binary_closing(strokes, iterations=1)
    lab, n = ndimage.label(strokes)
    objs = ndimage.find_objects(lab)
    boxes = []
    for i, sl in enumerate(objs):
        if sl is None:
            continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        h, w = y1 - y0, x1 - x0
        area = (lab[sl] == i + 1).sum()
        if h < min_h_frac * H or h > max_h_frac * H or w > max_h_frac * H * 1.6:
            continue
        if area < 0.12 * h * w and max(h, w) < 0.02 * H:  # thin noise
            continue
        boxes.append([x0, y0, x1, y1])
    # Merge fragments that overlap / are very close (same character split in pieces)
    merged = True
    while merged:
        merged = False
        out = []
        while boxes:
            b = boxes.pop()
            for j, c in enumerate(out):
                gap = 0.0012 * H
                if not (b[2] + gap < c[0] or c[2] + gap < b[0] or b[3] + gap < c[1] or c[3] + gap < b[1]):
                    nb = [min(b[0], c[0]), min(b[1], c[1]), max(b[2], c[2]), max(b[3], c[3])]
                    if (nb[3] - nb[1]) <= max_h_frac * H * 1.1 and (nb[2] - nb[0]) <= max_h_frac * H * 1.6:
                        out[j] = nb
                        merged = True
                        break
            else:
                out.append(b)
        boxes = out
    hs = sorted(b[3] - b[1] for b in boxes)
    if hs:  # drop boxes much smaller than the typical character
        med = hs[len(hs) // 2]
        boxes = [b for b in boxes if (b[3] - b[1]) >= 0.45 * med]
    boxes.sort(key=lambda b: (round(b[1] / (0.02 * H)), b[0]))
    return boxes, (W, H)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plate")
    ap.add_argument("--out")
    ap.add_argument("--json")
    a = ap.parse_args()
    boxes, (W, H) = detect(a.plate)
    print(f"{len(boxes)} boxes proposed on {a.plate} ({W}x{H})")
    if a.json:
        json.dump({"plate": a.plate, "size": [W, H], "boxes": [list(map(int, b)) for b in boxes]}, open(a.json, "w"))
    if a.out:
        im = Image.open(a.plate).convert("RGB")
        d = ImageDraw.Draw(im)
        for b in boxes:
            d.rectangle(b, outline=(255, 40, 40), width=4)
        im.save(a.out)


if __name__ == "__main__":
    main()
