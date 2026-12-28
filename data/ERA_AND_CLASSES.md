# Era scheme, character classes and source inscriptions

**Source chart:** S. T. Nandasara, *Development and Standardization of Sinhala Script Code for Digital Inclusion of Native Computer Users*, Doctor of Engineering dissertation, Nagaoka University of Technology, 2019. **Figure 10, "Illustration of the Evolution of Sinhala Script"** (p. 47 of the PDF). This is the figure on ResearchGate (fig4_277612133). A redrawn version, with the source inscription for each glyph, is in N. de Silva, "Survey on Publicly Available Sinhala NLP Tools and Research", arXiv:1906.02358 (v27, 2026), Appendix A, Figs 11–13. It uses the era scheme of Nandasara & Mikami (ICTer, 2016).

Files:
- PDFs: `literature/papers/A_sinhala_indic_historical/Nandasara2019_PhD_*.pdf` and `deSilva2019_Survey_*.pdf`
- Images: `data/external/evolution_chart/`. `nandasara2019_fig10_p47_0.png` is the full chart (1272×2151). `desilva_survey_fig12_13_*.png` are **429 individual glyph-cell images** from the survey version, which can be used directly as one-shot templates (RQ6/E8) once each is mapped to its (letter, era).

> **Licence:** the thesis keeps its copyright; the arXiv survey is under the arXiv non-exclusive licence (not CC). Using these glyphs as **templates in experiments, with citation**, is fine. **Redistributing** them in a published dataset needs permission from the authors (Nandasara / de Silva, the latter at UoM CSE).

## Proposed era scheme (agree with the supervisor)
| Era ID | Period | Chart column | Notes |
|---|---|---|---|
| E1 | 3rd–1st c. BC | 3-1 B.C. | Early Brahmi, cave inscriptions |
| E2 | 1st–3rd c. AD | 1-3 A.D. | Later Brahmi |
| E3 | 4th–5th c. AD | 4-5 A.D. | |
| E4 | 6th–7th c. AD | 6-7 A.D. | Transitional, inscriptions + pillars |
| E5 | 8th–10th c. AD | 8-10 A.D. | Medieval Sinhala, pillars |
| (E6) | 12th c. AD | 12 A.D. | Optional |
| (E7) | 15th c. AD | 15 A.D. | Optional |

Compare with the five-era scheme of Heenkenda & Fernando (2023), which is also in the literature review. Choose one and justify it in Ch. 4.

## Candidate character classes (about 40 with ancient forms)
Read from the chart; confirm by checking every cell.
- **Vowels:** a, ā, i, u, ū, e, o (æ and ǣ appear from the 8th–10th c.)
- **Consonants:** ka, kha, ga, gha, ca, cha, ja, jha, ṭa, ṭha, ḍa, ḍha, ṇa, ta, tha, da, dha, na, pa, pha, ba, bha, ma, ya, ra, la, va, śa, ṣa, sa, ha, ḷa

Not attested in the ancient columns (modern additions): ṁ, ḥ, ṛ, ḷ (vocalic), ai, au, ṅa, prenasalised letters (ṅga, ñja, ṇḍa, nda, mba), fa. **Exclude these.**
For few-shot splits, pick about 25–30 **base** classes and hold out about 10 **novel** classes, with every era represented.

## Source inscriptions behind the chart glyphs (use as a "find list" in EZ / IoC)
| Era | Inscriptions (dates as given in the chart) |
|---|---|
| 3–1 BC | Periyankulama (207–197 BC), Mihintale (207–197 BC), Situlpawwa (161–137 BC), Korawakgala (77–63 BC), Ritigala Weweltanne, Yatahalena Vihara, Gallena Vihara, Nuwaragala, Ritigala Andiyakanna, Boowattegala (all 22–7 BC), Rajagala (44–22 BC) |
| 1–3 AD | Anuradhapura (1–7), Situlpawwa (1–7), Maharatmale (7–18), Wallipuram (67–111), Viharagala (60–67), Pahala Kainattama (60–67) |
| 4–5 AD | Tonigala (301–328), Ruwanweliseya (337–365), Tissamaharama (406–428), Anuradhapura (437–452) |
| 6–7 AD | Kandanadu (517–518), Dakshina Thupa (639–650), Baron Paviliyan (639–650), Kuchchaveli (639–650), Murutawa (639–650) |
| 8–10 AD | Thiriyaya (733–771), Viyaulpotha (853–887), Dorabewila (915–923), Badulla (946–954), Polonnaruwa (982–1029), Indikatuseya (982–1029) |

**Leakage warning:** if these same inscriptions also supply training or query crops, the chart template and the query come from the same inscription. For E8, report results separately on inscriptions **not** in this list.

## ✅ Template set extracted (2026-12-28)
`data/external/chart_templates/` (gitignored; rebuild with `python data/tools/extract_chart_templates.py <survey.pdf> <out>`):
- **431 glyph images** mapped to (letter, era), plus `templates.csv` (path, letter_si, letter, era, era_dates, source_ref, page). Visually checked against Nandasara Fig. 10 (`contact_sheet.png`).
- Per era: E1 36 · E2 28 · E3 26 · E4 33 · E5 36 · E6 39 · E7 38 · P1737 36 · P1876 49 · P1891 61 · F1996 49. (The 1998 Unicode column is rendered text, not images; render it from a font if needed.)
- **41 letters attested in E1–E5**: a, ā, æ, ǣ, i, u, ū, e, o, ka, kha, ga, gha, ca, cha, ja, jha, ṭa, ṭha, ḍa, ḍha, ṇa, ta, tha, da, dha, na, pa, pha, ba, bha, ma, ya, ra, la, va, śa, ṣa, sa, ha, ḷa.
- `source_ref` (superscript inscription number, per era) is recorded for 155 of the 159 E1–E5 glyphs. Map the numbers to inscriptions using the table above. **Use this for the leakage control.**
- Caveat: a few crops include a stray superscript digit or table rule. Strip these in preprocessing (largest connected component / border clearing).

## ✅ Manual review (2026-12-28)
All 431 glyphs reviewed by the author on `review.html`: **428 correct, 3 excluded**. All three are composite cells in the 1891 column (anusvara and visarga printed as "අ(ං"-type combined forms; ī cell contains two letters), not mislabels. Review record: `data/annotations/chart_template_review_2026-12-28.csv`. **Use `data/external/chart_templates/templates_reviewed.csv` (428 glyphs) for all experiments.** All 159 ancient (E1–E5) glyphs passed review.
