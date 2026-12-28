# CLAUDE.md — MSc Research Workspace

## Project
MSc in Computer Science dissertation, University of Moratuwa (CSE). Student ID 248284B. Supervisor: Dr. Thanuja D. Ambegoda.
Topic: few-shot recognition of **ancient Sinhala inscription characters** using **Siamese / metric-learning networks** (core), benchmarked against CNN classifiers and modern baselines (ProtoNets, DINOv2/CLIP features, optional VLM zero-shot).
The original proposal (Jan 2025) is `248284B - Draft.pdf`; its extracted text is in `proposal/proposal_2025_extracted.txt`. Research restarted in Dec 2026 after a one-year gap.

**Master plan: `PLAN.md`.** Read it first. It holds the RQs, scope, methodology, timeline and checklist. Update checkboxes and dates as work progresses.

## Layout
- `proposal/` original proposal and any revised proposal drafts
- `literature/` `review_matrix.md` (one row per paper), `papers/` PDFs
- `data/raw/` source scans (do not modify) · `data/processed/` crops, labels, splits
- `code/` Python/PyTorch source (git repo)
- `experiments/` configs, logs, result tables and figures per experiment ID (E1–E6)
- `thesis/` LaTeX thesis on the official UoM template (`uomthesis.cls`; `main.tex` sets title/degree/abstract; `chapters/*.tex`; `references.bib`). Original template + formatting guide in `thesis/_template_original/`. Build: `tectonic -X compile main.tex` (or Overleaf). Figures use the `uomfigure` environment; tables use `table` with caption above; abbreviations use `\abbr{Long}{Short}`; text width is 14.5 cm.
- `notes/` meeting notes (`meetings.md`) and research log (`log.md`)

## Working conventions
- Scope is **isolated character recognition** only. Full OCR, translation and context models are Future Work. Push back on scope creep.
- Always split data **by inscription/source**, never by random crop, to avoid leakage.
- Few-shot results are reported as N-way K-shot accuracy with 95% CIs over 600+ episodes, and mean ± std over seeds.
- Never fabricate citations or results. Verify every reference exists (DOI/URL) before adding it to `references.bib`. Mark unverified items `TODO-verify`.
- Writing: academic British/Sri Lankan English, formal, critical rather than descriptive; IEEE numeric citations.
- Copyright: scans from *Inscriptions of Ceylon* / *Epigraphia Zeylanica* may not be redistributable. Flag this before any dataset release.
- Log significant decisions in `notes/log.md` with the date.
