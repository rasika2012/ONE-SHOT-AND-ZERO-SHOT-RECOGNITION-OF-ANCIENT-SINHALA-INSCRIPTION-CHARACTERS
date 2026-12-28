"""Extract one-shot glyph templates from the Sinhala script-evolution chart.

Source: de Silva, "Survey on Publicly Available Sinhala NLP Tools and Research",
arXiv:1906.02358 v27, Appendix A, Figs 12-13 (pages 73-74), which redraws the chart of
Nandasara (2019, Fig. 10) using the Nandasara & Mikami era scheme.

Each glyph is an embedded image. We assign it to an era column (from the header labels)
and a letter row (from the Sinhala row labels), crop it from a 400-dpi render, and record
the superscript source-inscription number.

Usage:  python extract_chart_templates.py <survey.pdf> <out_dir>
Needs:  pdfplumber (which bundles pypdfium2) and pillow.
Output: <out_dir>/images/*.png and <out_dir>/templates.csv
        (path, letter_si, letter, era, era_dates, source_ref, page)
"""
import sys, os, csv, unicodedata
import pdfplumber

ERAS = [('E1', '300BCE-1CE'), ('E2', '1-300CE'), ('E3', '300-500CE'), ('E4', '500-700CE'),
        ('E5', '700-1000CE'), ('E6', '1200CE'), ('E7', '1500CE'), ('P1737', '1737'),
        ('P1876', '1876'), ('P1891', '1891'), ('F1996', '1996'), ('F1998', '1998')]
TR = {'ං': 'ṁ', 'ඃ': 'ḥ', 'අ': 'a', 'ආ': 'ā', 'ඇ': 'æ', 'ඈ': 'ǣ', 'ඉ': 'i', 'ඊ': 'ī', 'උ': 'u', 'ඌ': 'ū',
      'ඍ': 'r̥', 'ඎ': 'r̥̄', 'ඏ': 'l̥', 'ඐ': 'l̥̄', 'එ': 'e', 'ඒ': 'ē', 'ඓ': 'ai', 'ඔ': 'o', 'ඕ': 'ō', 'ඖ': 'au',
      'ක': 'ka', 'ඛ': 'kha', 'ග': 'ga', 'ඝ': 'gha', 'ඞ': 'ṅa', 'ඟ': 'n̆ga', 'ච': 'ca', 'ඡ': 'cha', 'ජ': 'ja',
      'ඣ': 'jha', 'ඤ': 'ña', 'ඥ': 'jña', 'ඦ': 'n̆ja', 'ට': 'ṭa', 'ඨ': 'ṭha', 'ඩ': 'ḍa', 'ඪ': 'ḍha', 'ණ': 'ṇa',
      'ඬ': 'n̆ḍa', 'ත': 'ta', 'ථ': 'tha', 'ද': 'da', 'ධ': 'dha', 'න': 'na', 'ඳ': 'n̆da', 'ප': 'pa', 'ඵ': 'pha',
      'බ': 'ba', 'භ': 'bha', 'ම': 'ma', 'ඹ': 'm̆ba', 'ය': 'ya', 'ර': 'ra', 'ල': 'la', 'ව': 'va', 'ශ': 'śa',
      'ෂ': 'ṣa', 'ස': 'sa', 'හ': 'ha', 'ළ': 'ḷa', 'ෆ': 'fa'}
ASCII = {'ṁ': 'm_dot', 'ḥ': 'h_dot'}


def slug(s):
    s = ASCII.get(s, s)
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if c.isascii() and (c.isalnum() or c == '_'))


def main(pdf_path, out):
    os.makedirs(os.path.join(out, 'images'), exist_ok=True)
    pdf = pdfplumber.open(pdf_path)
    rows_out, n, unassigned = [], 0, 0
    for pn in (73, 74):
        p = pdf.pages[pn - 1]
        words = p.extract_words()
        hdr_top = min(w['top'] for w in words if w['text'] == 'Transliteration')
        skip = ('-', 'CE', 'BCE')
        starts = sorted(
            {round(w['x0']) for w in words if abs(w['top'] - (hdr_top - 6)) < 3 and w['x0'] > 150 and w['text'] not in skip}
            | {round(w['x0']) for w in words if abs(w['top'] - hdr_top) < 3 and w['x0'] > 320 and w['text'] not in skip})
        cols = [x + 16 for x in starts]
        assert len(cols) == 12, (pn, starts)
        rows = sorted((w['top'] + 6, [c for c in w['text'] if c in TR][0])
                      for w in words if w['x0'] < 75 and w['top'] > hdr_top + 8 and any(c in TR for c in w['text']))
        sup = [w for w in words if w['text'].isdigit() and w['x0'] > 150 and w['top'] > hdr_top + 8
               and w['bottom'] - w['top'] < 8]
        img = p.to_image(resolution=400)
        sc = 400 / 72
        for im in p.images:
            cx, cy = (im['x0'] + im['x1']) / 2, (im['top'] + im['bottom']) / 2
            if cx < 150:
                continue
            ci = min(range(12), key=lambda i: abs(cols[i] - cx))
            ri = min(range(len(rows)), key=lambda i: abs(rows[i][0] - cy))
            if abs(rows[ri][0] - cy) > 12 or abs(cols[ci] - cx) > 22:
                unassigned += 1
                continue
            ch = rows[ri][1]
            tr = TR[ch]
            era, erad = ERAS[ci]
            src = [w['text'] for w in sup if im['x1'] - 2 <= w['x0'] <= im['x1'] + 12 and im['top'] - 6 <= w['top'] <= im['bottom']]
            n += 1
            fn = f'{slug(tr)}__{era}__p{pn}_{n:03d}.png'
            bb = (im['x0'], im['top'], im['x1'], im['bottom'])
            img.original.crop(tuple(int(v * sc) for v in bb)).save(os.path.join(out, 'images', fn))
            rows_out.append(dict(path='images/' + fn, letter_si=ch, letter=tr, era=era, era_dates=erad,
                                 source_ref=';'.join(src), page=pn))
    with open(os.path.join(out, 'templates.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        wr.writeheader()
        wr.writerows(rows_out)
    print(f'saved {n} glyphs, {unassigned} unassigned')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
