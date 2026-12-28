"""Inter-annotator agreement between two VIA 2 projects covering the same images.

Boxes are matched per image by IoU >= 0.5 (greedy, highest IoU first). Cohen's kappa is
computed on the letter labels of the matched pairs. Unmatched boxes are reported separately
(they are detection disagreements, not label disagreements).

Usage: python via_agreement.py annotator_A.json annotator_B.json
"""
import json
import sys
from collections import Counter

from via_to_crops import bbox, first_key


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def load(p):
    m = json.load(open(p, encoding="utf-8"))
    m = m.get("_via_img_metadata", m)
    out = {}
    for rec in m.values():
        out[rec["filename"]] = [(bbox(r["shape_attributes"]), first_key(r["region_attributes"].get("letter", "")))
                                for r in rec.get("regions", []) if bbox(r["shape_attributes"])]
    return out


def cohen_kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0, po


def main(pa, pb):
    A, B = load(pa), load(pb)
    pairs, un_a, un_b = [], 0, 0
    for fn in set(A) & set(B):
        cand = sorted(((iou(x[0], y[0]), i, j) for i, x in enumerate(A[fn]) for j, y in enumerate(B[fn])), reverse=True)
        used_a, used_b = set(), set()
        for v, i, j in cand:
            if v < 0.5:
                break
            if i in used_a or j in used_b:
                continue
            used_a.add(i)
            used_b.add(j)
            pairs.append((A[fn][i][1], B[fn][j][1]))
        un_a += len(A[fn]) - len(used_a)
        un_b += len(B[fn]) - len(used_b)
    if not pairs:
        print("no matched boxes")
        return
    k, po = cohen_kappa(pairs)
    print(f"images compared: {len(set(A) & set(B))}; matched boxes: {len(pairs)}; unmatched A: {un_a}, B: {un_b}")
    print(f"raw agreement: {po:.3f}; Cohen's kappa: {k:.3f}")
    dis = Counter((a, b) for a, b in pairs if a != b)
    if dis:
        print("most common disagreements:", dis.most_common(10))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
