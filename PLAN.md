# MSc Research Plan — Restart (Dec 2026)

**Student:** Thilakarathna B.R.M (248284B) · MSc in Computer Science, CSE, University of Moratuwa
**Supervisor:** Dr. Thanuja D. Ambegoda
**Original proposal:** `248284B - Draft.pdf` (Jan 2025, accepted at MSc-Diploma stage)
**Working title (2025):** Template Matching with Siamese Neural Networks for Robust Recognition of Ancient Sinhala Inscription Characters

> Status legend: `[ ]` todo · `[~]` in progress · `[x]` done

---

## 0. Immediate admin (Week 1) — do these before anything technical

- [ ] Confirm with the university/faculty: re-registration status, **final submission deadline**, required progress reviews, and current thesis template/format rules.
- [ ] Email the supervisor: explain the gap, share this plan, ask for a meeting. Agree on scope changes (Section 2) before starting work.
- [ ] Write down what *already exists* from 2025: any images collected, crops, labels, code, notebooks, notes. Put them in `data/raw/` and `code/`.
- [ ] Fix the actual deadline into the timeline in Section 6.

---

## 1. Critical review of the 2025 proposal

### Strengths (keep)
- Clear, real problem: there is little data and few experts for ancient Sinhala inscriptions.
- Sensible core idea: metric learning (Siamese networks) fits a setting with few examples per class.
- Contributing a dataset is a valuable result in its own right.

### Weaknesses (must fix for a thesis)

| # | Issue | Why it matters | Fix |
|---|-------|----------------|-----|
| W1 | **Only 7 references**, 3 from one research group, newest from 2023 | An MSc thesis needs a broad, current literature base (aim for 50+) | Do a systematic literature update covering 2023–2026 (Section 3) |
| W2 | **No research questions or hypotheses** | Examiners judge a thesis against its RQs | Add 3–4 measurable RQs (Section 2.2) |
| W3 | The literature review is **descriptive bullet lists** with no critical comparison | It reads as a summary, not as an analysis of the gap | Rewrite as a thematic, critical review with a comparison table of prior work (method, script, dataset, accuracy) |
| W4 | **The gap is out of date**: "SNNs never applied to Sinhala" is weak in 2026. Few-shot learning, self-supervised and foundation models (DINOv2, CLIP, ViT) and vision-language models are now standard baselines | Reviewers will ask how this compares to modern methods | Reframe as a *comparison of few-shot and metric-learning approaches* for degraded ancient Sinhala, with SNN as the core and modern baselines included |
| W5 | **Chars74K has no Sinhala** and is very different from inscriptions, so the cross-dataset claim is weak | The transfer experiment may not mean much | Use Omniglot (50 alphabets, built for few-shot) plus modern Sinhala handwritten or printed datasets for pre-training; keep Chars74K only as an extra |
| W6 | **The method is vague**: no target class count, number of images, time periods, annotation protocol, split strategy, pair sampling, loss, or hyperparameters | The work can't be reproduced and the scope is unclear | Write a detailed methodology (Section 4) |
| W7 | **Data leakage risk**: random splits of crops from the same inscription inflate accuracy | This is the most common flaw in this research area | Split **by inscription / source page**, not by image |
| W8 | **Metrics are incomplete**: accuracy/P/R/F1 only | Few-shot work is evaluated with N-way K-shot accuracy, top-k, and ROC/AUC for verification | Add a standard few-shot evaluation protocol, confidence intervals, and significance tests |
| W9 | **The scope promises too much**: "contextual/linguistic understanding", "user-friendly tools", full OCR | These are never delivered, and examiners will notice | Limit scope to **isolated character recognition**. List context, translation and full-page OCR under Future Work |
| W10 | **Copyright and licensing** of scans from *Inscriptions of Ceylon* / *Epigraphia Zeylanica* aren't addressed, yet the proposal promises to publish the dataset | Publishing may not be legally possible | Check licensing with the Dept. of Archaeology or the publisher. Fallback: release crops/features/annotations plus source references, or field photos taken with permission |
| W11 | No timeline, risk analysis, or ethics section | Required for the restart and for progress reviews | Added below |
| W12 | Minor errors: truncated "90" in the split description (Sec 4.1.3), date "01 2025", "HybridNet" naming, AlexNet presented as the main feature extractor (outdated) | Polish | Fix during the rewrite |

---

## 2. Updated research framing

### 2.1 Suggested revised title (agree with the supervisor)
> **One-Shot and Zero-Shot Recognition of Ancient Sinhala Inscription Characters: Siamese Metric Learning versus Vision-Language Foundation Models**
> *(alt: "Siamese Metric Learning for Robust Few-Shot Recognition of Degraded Ancient Sinhala Inscription Characters")*

This keeps the SNN core, frames the contribution around one-shot learning and robustness, and adds a benchmark against current vision-language models (VLMs). The SNN stays the core because it is reproducible and fully under our control; the VLMs are strong, current baselines, not the method itself.

### 2.2 Research questions
- **RQ1:** How well do Siamese / metric-learning models recognise ancient Sinhala characters compared with standard CNN classifiers when there are only a few labelled examples per class (1, 5 and 10 shots)?
- **RQ2:** Which backbone and loss combination works best? Backbones: CNN from scratch, ResNet/EfficientNet (ImageNet), DINOv2/ViT (self-supervised). Losses: contrastive, triplet, ProtoNet-style.
- **RQ3:** Does pre-training on other scripts (Omniglot, modern Sinhala handwriting) improve recognition of ancient characters, including character classes never seen in training?
- **RQ4:** How robust are the models to degradation (erosion, noise, low contrast)? Measure accuracy across graded levels of real and synthetic degradation.
- **RQ5:** How do general vision-language models (GPT/Claude/Gemini-class; open models such as Qwen-VL) perform zero-shot and with few in-context examples on the same test set, compared with a small specialised one-shot metric model? Does a hybrid (SNN shortlists the top-k, the VLM picks one) help?
- **RQ6:** Can characters be recognised **one-shot from published script-evolution charts** (one example glyph per character per period) with no inscription training data for those classes?

### 2.3 Contributions (what the thesis will claim)
1. A curated, annotated dataset of ancient Sinhala inscription characters, with a documented annotation protocol and leakage-safe splits.
2. A systematic benchmark of Siamese and metric-learning methods against CNN and modern baselines under a few-shot protocol.
3. A degradation-robustness analysis.
4. Open-source code for reproducibility.

### 2.4 Scope
- **In scope:** isolated character crops, a defined set of periods (e.g. Brahmi-era to ~10th–13th c.; pick based on available data), and character-level recognition and verification.
- **Cropping:** characters are cropped **manually or semi-automatically** (drawing boxes in an annotation tool) as a data-preparation step, described in Ch. 4 with no novelty claimed. *Automatic* segmentation is **out of scope**. EpiSAM is optional, worth using only if manual cropping proves too slow.
- **Era and character list:** see `data/ERA_AND_CLASSES.md` (Nandasara 2019 chart: 5 ancient eras, about 40 attested letters, 32 source inscriptions).
- **Out of scope (Future Work):** full-line or page OCR, automatic segmentation of whole inscriptions, transliteration or translation, linguistic context models, end-user application.

---

## 3. Literature review update (Weeks 1–4)

> **[x] First pass done (2026-12-28):** 123 verified references (79 from 2022–2026), 104 open-access PDFs downloaded. See `literature/README.md` for the synthesis and gap statement, `literature/MANUAL_DOWNLOADS.md` for papers to fetch and items to verify, and `thesis/references.bib`.
> Key motivating evidence: the Sinhala CNN in Ruwanmini 2023 drops from about 95% (clean) to about 45% (real estampages). VLMs fail on rare glyphs (OBI-Bench 2025; Zhang 2024). RAR re-ranking has not been tested on classes the VLM doesn't know.
> **Next:** read the top 20 papers in depth, fetch the manual PDFs, and draft Chapter 3 using the outline in `literature/README.md` §4.

Goal: **50–70 references**, at least 40% from 2022–2026. Keep a `literature/review_matrix.md` table (columns: citation, year, script, data, method, metric, result, relevance, limitation).

Themes to search:
1. **Sinhala and Brahmi inscription and OCR work.** Ruwanmini et al. and newer work; Sinhala handwritten and printed OCR; Brahmi, Tamil-Brahmi, Grantha and Tamil inscription recognition; Indic historical OCR.
2. **Historical document and epigraphy recognition generally.** Ancient Chinese (oracle bone), Greek (Ithaca/Aeneas by DeepMind), cuneiform, Maya glyphs, and Arabic manuscripts.
3. **Siamese and metric learning.** Koch et al. 2015 (the original one-shot Siamese), contrastive vs triplet vs ArcFace/CosFace losses, hard-negative mining.
4. **Few-shot learning.** Matching Networks, Prototypical Networks, Relation Networks, and the "simple baseline" papers (Chen et al. 2019; Tian et al. 2020). The Omniglot benchmark.
5. **Self-supervised and foundation backbones.** SimCLR, DINO/DINOv2, ViT, CLIP; their use for few-shot character and glyph recognition.
6. **Data scarcity remedies.** Augmentation, synthetic degradation, font-based or diffusion-based synthetic glyphs, transfer learning.
7. **Vision-language models and OCR-free models for OCR and historical text** (2023–2026): how VLMs perform on low-resource and historical scripts, in-context few-shot image classification, and OCR-free models (Donut, Nougat, GOT-OCR, Florence-2, Qwen-VL, olmOCR). Required for RQ5.
8. **Evaluation practice.** N-way K-shot protocols, leakage in splits, confidence intervals.

Tools: Google Scholar, Semantic Scholar, IEEE Xplore, ACL Anthology, arXiv. Use Zotero for references and export BibTeX to `thesis/references.bib`.

---

## 4. Methodology (detailed)

### 4.1 Dataset
- **Sources:** *Inscriptions of Ceylon* (Paranavitana) and *Epigraphia Zeylanica* plates. Optionally, field or museum photos (with permission) and Dept. of Archaeology estampages.
- **Targets (set realistic minimums):** about 30–60 character classes, ideally 20+ samples per class for the main classes. Expect a long tail, which few-shot methods handle well.
- **Pipeline:** scan at 300+ dpi → grayscale → denoise (Gaussian / non-local means) → contrast enhancement (CLAHE) → binarisation (Otsu / Sauvola, *compare both*) → semi-automatic segmentation (connected components plus manual correction) → crop → pad to square → resize (e.g. 105×105 or 224×224).
- **Annotation:** use a tool such as Label Studio or CVAT with a written labelling guide. Have an expert or a second annotator re-label a subset to report **inter-annotator agreement (Cohen's κ)**. Speed up labelling by having the SNN suggest labels for human approval (human-in-the-loop).
- **Metadata per crop:** source, inscription ID, period/century, degradation level (e.g. 1–3), class label.
- **Splits:** by inscription/source. Also make a **novel-class split**, with some classes held out entirely, to test generalisation to unseen characters.
- **Data card:** document the dataset with a datasheet ("Datasheets for Datasets").

### 4.2 Models
| Group | Models |
|-------|--------|
| Baselines | Classical template matching (normalised cross-correlation / HOG + kNN); CNN classifier (from scratch); fine-tuned ResNet-18/50 or EfficientNet |
| Core | Siamese network (contrastive loss); Siamese/triplet network (triplet loss with hard-negative mining) |
| Modern | Prototypical Network; frozen DINOv2/CLIP features + nearest-prototype; optionally a fine-tuned ViT-S |
| Transfer | All metric models pre-trained on Omniglot, **InscriptionOCR Brahmi (~200k images, Khalane 2026)** and **BrahmiGAN Early Brahmi (Zenodo, Surasinghe & Thanikasalam 2026)**, plus Sinhala handwriting if available; then fine-tuned or evaluated on inscriptions |
| Font templates | Rendered Sinhala Unicode font glyphs as one-shot support (a zero-inscription-data setting, cf. De Gregorio 2026, Li 2020) |
| Foundation / VLM (RQ5) | Zero-shot VLM prompting (pick 2–3 models: one closed API, one open such as Qwen2.5-VL); few-shot in-context prompting with the same 1/5 support images the SNN gets; optional hybrid of SNN top-5 shortlist plus VLM re-ranking. Fix model versions and prompts, log costs, and run each query three times to measure variance |
| Chart templates (RQ6) | Support set taken only from script-evolution chart glyphs (e.g. Paranavitana-style tables of letter forms per period); query set taken from real inscription crops |

### 4.3 Experiments
- **E1:** N-way K-shot evaluation (5-way and 20-way; 1, 5 and 10 shots), averaged over 600+ episodes with 95% confidence intervals. Answers RQ1/RQ2.
- **E2:** Closed-set classification on the full dataset: top-1/top-5 accuracy, macro P/R/F1, confusion matrix, and the most-confused character pairs.
- **E3:** Verification (same/different pair): ROC, AUC, EER.
- **E4:** Cross-dataset transfer: no pre-training vs Omniglot vs Omniglot plus Sinhala handwriting. Answers RQ3.
- **E5:** Robustness: accuracy per degradation level, plus synthetic corruption sweeps (noise, blur, erosion, occlusion). Answers RQ4.
- **E6:** Ablations: preprocessing on/off, binarisation method, augmentation, embedding size, loss.
- **E7:** VLM benchmark: zero-shot, 1-shot and 5-shot in-context, and the SNN+VLM hybrid. Evaluate on the same episodes as E1 (where API cost allows, use a fixed subset of about 500–1000 queries). Answers RQ5. *Rough cost: under USD 50–100 for one closed model at this size; open models run on a Colab/Kaggle GPU.*
- **E8:** Chart-template one-shot: support set from evolution charts only. Compare SNN, DINOv2 nearest-prototype, VLM, and classical template matching. Answers RQ6.
- **Visualisation:** t-SNE/UMAP of embeddings; Grad-CAM saliency maps; failure-case gallery.
- **Statistics:** report mean ± std over 3–5 seeds. Use paired tests (e.g. McNemar or Wilcoxon) when comparing the best models.

### 4.4 Tooling
Python, PyTorch, timm, `pytorch-metric-learning` or `learn2learn`, OpenCV, scikit-learn, Weights & Biases or MLflow for experiment tracking. Train on a GPU: Colab/Kaggle or a university server. Use git for code and LaTeX for the thesis (UoM template / Overleaf).

---

## 5. Thesis structure (target ~60–90 pages)

1. Introduction: motivation, problem, RQs, contributions, scope, thesis outline
2. Background: Sinhala script evolution and epigraphy; deep learning; metric and few-shot learning
3. Literature Review: critical and thematic, with comparison tables, ending in the gap
4. Dataset: collection, preprocessing, annotation, statistics, splits, licensing, datasheet
5. Methodology: models, losses, training, evaluation protocol
6. Experiments & Results: E1–E6
7. Discussion: answers to the RQs, error analysis, limitations, threats to validity
8. Conclusion & Future Work (full OCR, context models, other scripts, tooling)
- References, Appendices (labelling guide, hyperparameters, extra results)

Also plan for: **one paper submission** (e.g. MERCon, ICTer, ICARC, or an ACM/IEEE workshop on historical documents such as HIP@ICDAR). This strengthens the thesis.

---

## 6. Timeline (REVISED 2026-12-28 to the official 2027 deadlines)

### Official deadlines (MSc in CS, 2027)
| Date (soft deadline) | Item | Notes |
|---|---|---|
| **31 Jan 2027** | **Intent to Graduate form** | Critical: starts the appointment of the examination panel. Needs an agreed **title**, so settle it with the supervisor in January |
| **30 Apr 2027** | **Initial Thesis Submission** | A **complete thesis** (all chapters, results, abstract), sent to examiners |
| **30 Jun 2027** | **Final Thesis Submission** | After examiner corrections |
| ~End Jul 2027 | Convocation supplication form | Form opens March 2027 |

That leaves **about 17 weeks** to a complete thesis. The scope is tightened to fit (see "Scope guard" below).

### Week-by-week plan
| Wk | Dates | Research | Writing | Milestone |
|----|-------|----------|---------|-----------|
| 1 | 29 Dec – 4 Jan | Email supervisor; download EZ vols; run code on Omniglot | Send Ch 1–3 PDF + plan to supervisor | Meeting booked |
| 2 | 5 – 11 Jan | **Supervisor meeting**: approve title, scope, eras, class list. Set up annotation tool | | Title agreed |
| 3–6 | 12 Jan – 8 Feb | **Dataset**: find the inscriptions, crop and label (target ≥ 20 inscriptions, ≥ 1,500 crops, ~30–41 classes); second annotator on 10–20%; splits | Ch 4 (Dataset) drafted alongside | **Intent to Graduate form submitted by 31 Jan** |
| 5–7 | 2 – 22 Feb | Baselines on Sinhala: template matching, CNN, DINOv2/CLIP (E1/E2) | Ch 5 (Methodology) draft | Dataset v1 frozen (8 Feb) |
| 7–10 | 16 Feb – 15 Mar | **Core**: Siamese (contrastive / triplet / ArcFace), transfer from Omniglot/Brahmi (E3, E4); chart-template one-shot (E8) | Ch 5 done | Core results (15 Mar) |
| 9–11 | 2 – 22 Mar | **VLM benchmark** (E7): 1 open + 1 closed model, zero-shot and few-shot; hybrid if time allows. Robustness (E5) | Ch 6 (Results) as results arrive | All experiments done (22 Mar) |
| 12–13 | 23 Mar – 5 Apr | Statistics, figures, error analysis | Ch 6, Ch 7 (Discussion), Ch 8 (Conclusion), abstract | **Full draft v1 to supervisor (5 Apr)** |
| 14–16 | 6 – 26 Apr | Fix gaps the supervisor finds | Revise; proofread; plagiarism check; format check | Final draft (26 Apr) |
| 17 | 27 – 30 Apr | | Fill in the submission form | **Initial submission (30 Apr)** |
| — | May – Jun | Respond to examiners; draft a paper from the results | Corrections | **Final submission (30 Jun)** |
| — | Mar – Jul | | | Supplication form (opens March; due end of July) |

### Scope guard (to fit 17 weeks)
- **Must have:** dataset; E1–E4 (Siamese vs baselines, losses, transfer); E8 (chart templates); E7 with **two** VLMs (one open, one closed), zero-shot and few-shot; basic robustness (E5 on real degradation levels and one synthetic sweep).
- **Nice to have** (drop if behind by 15 Mar): SNN+VLM hybrid, extra losses or backbones, full ablations (E6), self-supervised pre-training on inscription crops, EpiSAM.
- **After 30 April:** conference paper (MERCon / ICTer).
- Write while experimenting. No chapter waits for "all results".

## 7. Risks & mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Too few samples per class | High | Few-shot framing, augmentation, synthetic degradation, merge rare classes, report on the long tail honestly |
| Labelling takes too long | High | Semi-automatic labelling, limit class set/periods, get help from an epigraphy expert |
| Dataset can't be published (copyright) | Medium | Release annotations, code and source references; seek permission early |
| No GPU access | Medium | Colab Pro/Kaggle; use small backbones and frozen features |
| Time lost again (work and life) | Medium | Weekly fixed research hours, fortnightly supervisor check-ins, keep `notes/log.md` updated |
| VLM API cost, version drift or rate limits | Medium | Fix the model version and date, cache every response, use a fixed query subset, keep an open-weights VLM as a reproducible option |
| VLMs score near chance on ancient Sinhala | High | That is itself a finding: report it, and show the hybrid and the specialised model as the remedy |
| Modern baselines beat SNN | Medium | This is still a valid finding: the thesis is a benchmark plus dataset, not "SNN wins" |

---

## 8. Ethics & data
- Get permission or check licences for any scanned plates or photographs; credit all sources.
- No personal data is involved. Treat cultural heritage respectfully and consult archaeology experts on readings.

---

## 9. Next 7 days — concrete checklist
- [x] Draft thesis Ch 1–3 (first drafts, 2026-12-28)
- [ ] Email the supervisor (Section 0). Deadlines confirmed: Intent form 31 Jan, initial thesis 30 Apr, final 30 Jun 2027
- [ ] Gather all existing 2025 materials into this folder
- [ ] Set up Zotero and run the first literature searches on themes 1, 3 and 4 (15+ papers)
- [ ] Create `literature/review_matrix.md`
- [ ] Set up a git repo and Python environment in `code/`
- [ ] Decide the target periods and the character class list (with the supervisor or an expert)
