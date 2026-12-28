"""Character box proposals v2: size-normalised, line-aware.

Idea (from the author's review of v1): on one plate the characters are roughly the same size,
so (1) estimate the plate's line pitch and character size, (2) assign stroke fragments to text
lines, (3) merge fragments that fit inside one character cell (a degraded character broken into
parts), (4) drop specks far smaller than a character, and (5) split boxes that are clearly
2-3 characters wide. Boxes come out in reading order (line by line, left to right), which is
what the transliteration-alignment step needs.

Usage:
  python detect_char_boxes_v2.py <plate.jpg> [--out preview.png] [--json boxes.json] [--white-on-black|--black-on-white]
"""
import argparse
import json

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, signal



def otsu(x):
    h, e = np.histogram(x, bins=256, range=(0, 256))
    w = np.cumsum(h); m = np.cumsum(h * np.arange(256))
    wb, mt = w[:-1], m[-1]
    mb = m[:-1] / np.maximum(wb, 1)
    mf = (mt - m[:-1]) / np.maximum(w[-1] - wb, 1)
    return int(np.argmax(wb * (w[-1] - wb) * (mb - mf) ** 2))


def impression_mask(g):
    """The estampage = large region darker than the paper (adaptive, works for dark and light-grey impressions)."""
    sm = ndimage.gaussian_filter(g, 15)
    dark = sm < otsu(sm)
    lab, n = ndimage.label(dark)
    if n == 0:
        return np.ones_like(g, bool)
    sizes = ndimage.sum(dark, lab, range(1, n + 1))
    keep = np.isin(lab, np.nonzero(sizes >= 0.15 * sizes.max())[0] + 1)
    return ndimage.binary_fill_holes(ndimage.binary_closing(keep, iterations=15))


def stroke_mask(g, white_on_black=True, mode="page"):
    mask = impression_mask(g) if white_on_black else np.ones_like(g, bool)
    inner = ndimage.binary_erosion(mask, iterations=12 if mode == "page" else 6) if white_on_black else mask
    if mode == "page":   # EZ plates: high-contrast dark estampages (validated)
        local = ndimage.uniform_filter(g, size=61)
        s = (g > local + 28) if white_on_black else (g < local - 28)
        s = ndimage.binary_opening(s & inner, iterations=1)
        return s, inner
    # crop mode (db.inscriptions.lk): low-contrast grey impressions, often halftone-screened.
    # Blur away the halftone dots, take the residual against a broad local mean, and normalise
    # it by ONE robust spread for the whole impression (not per-pixel std, which amplifies speckle).
    H = g.shape[0]
    b = ndimage.gaussian_filter(g, max(1.0, H / 650))
    r = b - ndimage.uniform_filter(b, size=max(31, int(H / 8) | 1))
    r = r if white_on_black else -r
    vals = r[inner]
    if vals.size == 0:
        return np.zeros_like(g, bool), inner
    med = np.median(vals)
    mad = np.median(np.abs(vals - med)) * 1.4826 + 1e-6
    s = ((r - med) / mad > 1.6) & inner
    s = ndimage.binary_opening(s, iterations=1)
    return s, inner


def line_pitch(s, inner, mode="auto"):
    """Dominant line period of the row ink profile.

    Two regimes (each validated on real plates):
      * full scanned page (mode='page'; auto = image height >= 2500 px, e.g. 300-dpi EZ page scans):
        search 2-9% of the page height, take the strongest autocorrelation peak
        (Tonigala 97 px, Tiriyay 98 px, Ritigala 101 px, Badulla 118 px);
      * tight crop of the impression (mode='crop'; e.g. db.inscriptions.lk estampages): search
        3-40% of the impression height, take the first strong peak (fundamental),
        after removing slow brightness trends (No. 24: 164 px).
    """
    cols = np.nonzero(inner.any(0))[0]
    rows = np.nonzero(inner.any(1))[0]
    if len(cols) == 0:
        return None
    H = s.shape[0]
    imp_h = rows.max() - rows.min() + 1
    prof = s[:, cols.min():cols.max() + 1].mean(1).astype(np.float64)
    page_mode = (H >= 2500) if mode == "auto" else (mode == "page")
    if page_mode:
        prof = ndimage.gaussian_filter1d(prof, 0.005 * H)
        seg = prof[rows.min():rows.max() + 1]
        seg = seg - seg.mean()
        lo, hi = int(0.02 * H), int(0.09 * H)
    else:
        prof = ndimage.gaussian_filter1d(prof, max(2.0, 0.006 * imp_h))
        seg = prof[rows.min():rows.max() + 1]
        seg = seg - ndimage.uniform_filter1d(seg, max(5, int(0.25 * len(seg))))
        lo, hi = max(8, int(0.03 * imp_h)), int(0.4 * imp_h)
    ac = np.correlate(seg, seg, mode="full")[len(seg) - 1:]
    hi = min(hi, len(ac) - 1)
    pk, _ = signal.find_peaks(ac[:hi + 1])
    pk = [int(x) for x in pk if x >= lo]
    if not pk:
        return None
    if page_mode:
        lag = max(pk, key=lambda x: ac[x])
    else:
        top = max(ac[x] for x in pk)
        lag = next(x for x in pk if ac[x] >= 0.6 * top)
    return lag, prof


def track_lines(prof, pitch, inner):
    """Line centres: start at the strongest row peak, then step +/- one pitch at a time and
    snap to the local maximum within +/-30% of the pitch (tolerates drift and faint lines)."""
    rows = np.nonzero(inner.any(1))[0]
    if len(rows) == 0:
        return np.array([len(prof) // 2])
    top, bot = rows.min(), rows.max()
    start = top + int(np.argmax(prof[top:bot + 1]))
    found = [start]
    for direction in (-1, 1):
        y = start
        while True:
            guess = y + direction * pitch
            lo, hi = int(guess - 0.3 * pitch), int(guess + 0.3 * pitch)
            if hi < top or lo > bot:
                break
            lo, hi = max(lo, top), min(hi, bot)
            if hi <= lo:
                break
            y = lo + int(np.argmax(prof[lo:hi + 1]))
            found.append(y)
    return np.array(sorted(set(found)))


def detect(path, white_on_black=True, debug=False, mode="auto"):
    g = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    H, W = g.shape
    page = (g.shape[0] >= 2500) if mode == "auto" else (mode == "page")
    s, inner = stroke_mask(g, white_on_black, "page" if page else "crop")
    lp = line_pitch(s, inner, mode)
    pitch = lp[0] if lp else int(0.03 * H)
    ch = 0.72 * pitch            # character height ~ 70% of line pitch
    cw = 0.95 * ch               # Brahmi/Sinhala glyphs are roughly square
    # Line centres = peaks of the smoothed row profile, at least 0.75 pitch apart
    prof = ndimage.gaussian_filter1d(lp[1] if lp else s.mean(1).astype(float), pitch / 8)
    peaks = track_lines(prof, pitch, inner)
    lab, n = ndimage.label(s)
    objs = ndimage.find_objects(lab)
    comps = []
    for i, sl in enumerate(objs):
        if sl is None:
            continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        ink = int((lab[sl] == i + 1).sum())
        if ink < 0.004 * ch * cw:          # specks
            continue
        if (y1 - y0) > 1.8 * ch or (x1 - x0) > 4 * cw:  # cracks, plate edges, rules
            continue
        comps.append([x0, y0, x1, y1, ink])
    if len(peaks) == 0:
        peaks = np.array([H // 2])
    # Assign each component to the nearest line centre (within 0.6 pitch)
    lines = {k: [] for k in range(len(peaks))}
    for c in comps:
        cy = (c[1] + c[3]) / 2
        k = int(np.argmin(np.abs(peaks - cy)))
        if abs(peaks[k] - cy) <= 0.6 * pitch:
            lines[k].append(c)
    boxes = []
    for k in sorted(lines):
        cs = sorted(lines[k], key=lambda c: c[0])
        clusters = []
        for c in cs:
            if clusters:
                cl = clusters[-1]
                ux0, ux1 = min(cl[0], c[0]), max(cl[2], c[2])
                gap = c[0] - cl[2]
                if (ux1 - ux0) <= 1.15 * cw and gap <= 0.35 * cw:
                    cl[0], cl[1], cl[2], cl[3], cl[4] = ux0, min(cl[1], c[1]), ux1, max(cl[3], c[3]), cl[4] + c[4]
                    continue
            clusters.append(list(c))
        for cl in clusters:
            w = cl[2] - cl[0]
            parts = max(1, int(round(w / cw))) if w > 1.6 * cw else 1
            for p in range(parts):
                x0 = cl[0] + p * w / parts
                x1 = cl[0] + (p + 1) * w / parts
                # vertical extent: at least 0.75 ch, centred on the line
                cy = peaks[k]
                y0 = min(cl[1], cy - 0.375 * ch)
                y1 = max(cl[3], cy + 0.375 * ch)
                boxes.append([int(x0), int(max(0, y0)), int(x1), int(min(H, y1)), cl[4] / parts, k])
    if boxes:  # drop clusters with too little ink compared with a typical character
        med = float(np.median([b[4] for b in boxes]))
        boxes = [b for b in boxes if b[4] >= 0.25 * med]
    # Non-maximum suppression: overlapping proposals (IoU > 0.35) keep the one with more ink
    boxes.sort(key=lambda b: -b[4])
    kept = []
    for b in boxes:
        ok = True
        for c in kept:
            ix = max(0, min(b[2], c[2]) - max(b[0], c[0]))
            iy = max(0, min(b[3], c[3]) - max(b[1], c[1]))
            inter = ix * iy
            union = (b[2] - b[0]) * (b[3] - b[1]) + (c[2] - c[0]) * (c[3] - c[1]) - inter
            if union and inter / union > 0.35:
                ok = False
                break
        if ok:
            kept.append(b)
    boxes = sorted(kept, key=lambda b: (b[5], b[0]))  # reading order: line, then x
    info = {"pitch": int(pitch), "char_h": int(ch), "char_w": int(cw), "lines": int(len(peaks))}
    return [b[:4] + [b[5]] for b in boxes], (W, H), info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plate")
    ap.add_argument("--out")
    ap.add_argument("--json")
    ap.add_argument("--black-on-white", action="store_true")
    ap.add_argument("--mode", default="auto", choices=["auto", "page", "crop"])
    a = ap.parse_args()
    boxes, (W, H), info = detect(a.plate, white_on_black=not a.black_on_white, mode=a.mode)
    print(f"{len(boxes)} boxes on {a.plate} ({W}x{H}); {info}")
    if a.json:
        json.dump({"plate": a.plate, "size": [W, H], "info": info,
                   "boxes": [dict(bbox=b[:4], line=b[4]) for b in boxes]}, open(a.json, "w"))
    if a.out:
        im = Image.open(a.plate).convert("RGB")
        d = ImageDraw.Draw(im)
        for b in boxes:
            d.rectangle(b[:4], outline=(255, 40, 40), width=4)
        im.save(a.out)


if __name__ == "__main__":
    main()
