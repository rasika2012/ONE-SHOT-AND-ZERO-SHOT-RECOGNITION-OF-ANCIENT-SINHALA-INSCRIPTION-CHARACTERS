# Labelling plan: which plates to annotate first

Source: 136 plates from *Epigraphia Zeylanica* Vols 1–4 (`data/raw/plates/`). Each plate is identified from its printed caption in `data/raw/plates_index.csv`: 121 distinct inscription IDs; 6 photos/non-inscriptions and 2 Tamil plates to skip.

## Priority 1: plates of inscriptions used as chart sources (era known from the chart)
These have a known era, and the chart shows how each letter looks in them, which makes labelling easier. **Caution:** the chart glyphs come from these same inscriptions, so in experiment E8 (chart-template one-shot) these plates must be **excluded from the query set or reported separately** (leakage).

| Plate ID | File(s) | Inscription | Era |
|---|---|---|---|
| EZ1-PL18 | EZ1_p199, p200 | Ritigala: Āṇḍiyākanda cave inscriptions | **E1** |
| EZ1-PL19 | EZ1_p209, p210 | Ritigala: Vēväl-tänna and other caves | **E1** |
| EZ1-PL13 | EZ1_p109 | (a) Maha-Ratmale rock · (b) Perumāiyan-kulam (Periyankulama) rock | E2 (a) / **E1** (b) |
| EZ3-PL13 | EZ3_p213 | Vihāregala; Pahala Kayinattama rock inscriptions | E2 |
| EZ3-PL14 | EZ3_p226 (+ duplicate p234) | Tonigala rock inscription of Śrīmeghavarṇa | E3 |
| EZ3-PL12 | EZ3_p207 | Kuccavēli rock inscription | E4 |
| EZ4-PL13 | EZ4_p178 | Steps near Burrows' Pavilion (I–VIII) | E4 |
| EZ4-PL16 | EZ4_p202, p203 | Tiriyāy rock inscription | E5 |
| EZ3-PL5 | EZ3_p110 | Badulla pillar inscription | E5 |
| EZ4-PL7 | EZ4_p090 | Poḷonnaruva pillar inscription of Mahinda V | E5 |
| EZ3-PL17–19 | EZ3_p264, p268, p272 | Iňdikaṭusǟya copper plaques | E5 |

To check (probable matches): EZ1-PL4/5/6 Vessagiri caves (likely E1–E2), EZ4-PL12 Vessagiriya rock inscriptions (E3?), EZ3-PL8 Ruvanvälisǟya pillar (date to confirm), EZ4-PL14 "Seven Sinhalese inscriptions" (may include Murutawa, E4).

## Priority 2: other inscriptions, to fill eras and add independent (non-chart) inscriptions
Read each inscription's date from the article text in the volume PDF (`data/raw/sources/EZ_Vol*_noolaham.pdf`, the page just before or after the plate). Enter it in `era` in VIA (and in `plates_index.csv`). Aim for at least 3 non-chart inscriptions per era (E2–E5), so that E8 can be evaluated without leakage.

## Coverage gap
- **E1 (3rd–1st c. BC):** only the Ritigala caves and Periyankulama so far. More Early Brahmi needs *Inscriptions of Ceylon* Vol. I (library) or BrahmiGAN (Zenodo) as a stand-in.
- Vols 1–4 are strong for E4–E5 (6th–10th c.).

## Skip
Photos/non-inscriptions: EZ1-PL3, EZ2-PL18, EZ2-PL19, EZ2-PL36, EZ3-PL20, EZ3-PL21. Tamil: EZ2-PL35, EZ3-PL38 (part II). Duplicate scans: EZ2_p110, EZ2_p156, EZ3_p234.

## Suggested pace (to have dataset v1 by 8 Feb)
Week of 12 Jan: Priority 1 (11 plates). Weeks of 19 and 26 Jan: 15–20 Priority 2 plates spread across eras. Week of 2 Feb: double-annotation subset, κ, export, freeze v1.
