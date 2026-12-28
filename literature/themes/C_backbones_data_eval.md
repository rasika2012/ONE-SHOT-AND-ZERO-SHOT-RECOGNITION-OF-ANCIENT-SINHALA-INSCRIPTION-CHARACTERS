# Theme C: Backbones, Data-Scarcity Remedies, and Evaluation Practice

Thesis context: one-shot / zero-shot recognition of ancient Sinhala inscription characters with Siamese metric learning, benchmarked against CNNs, DINOv2/CLIP features and vision-language models.

Compiled 2026-12-28. **33 papers** (C1: 15, C2: 11, C3: 7). Each entry was checked against an arXiv abstract page, a Crossref DOI record, or the publisher/JMLR page. Open-access PDFs are in `literature/papers/C_backbones_data_eval/` (27 PDFs). Summaries of the 2024–2026 papers are based on their abstracts as I read them. Numbers quoted come from those abstracts only.

---

## C1. Backbones and self-supervised / foundation vision features

### [C1-1] K. He, X. Zhang, S. Ren, and J. Sun, "Deep residual learning for image recognition," in *Proc. IEEE CVPR*, 2016, pp. 770–778.
- Year: 2016 | DOI: 10.1109/CVPR.2016.90 | arXiv:1512.03385
- PDF: He2016_Deep_Residual_Learning.pdf
- Summary: Introduces residual (identity-shortcut) connections that make very deep CNNs (50–152 layers) trainable. Won ILSVRC 2015. ResNet-18/50 became the default backbone for transfer learning and Siamese/metric-learning encoders.
- Relevance: The obvious CNN baseline and a candidate Siamese twin encoder. ImageNet-pretrained ResNet-18/50 is the reference point the DINOv2/CLIP features are compared against.
- Limitation: Trained with supervision on natural images. Its features can be texture-biased and don't transfer well to binarized stroke images unless fine-tuned.

### [C1-2] M. Tan and Q. V. Le, "EfficientNet: Rethinking model scaling for convolutional neural networks," in *Proc. ICML*, PMLR vol. 97, 2019.
- Year: 2019 | arXiv:1905.11946
- PDF: Tan2019_EfficientNet.pdf
- Summary: Proposes compound scaling of depth, width and resolution, plus an NAS-derived base network (B0). The resulting B0–B7 family gives better accuracy for fewer parameters and FLOPs than earlier CNNs.
- Relevance: A light second CNN baseline. EfficientNet-B0 suits small datasets and limited GPU budgets.
- Limitation: Depthwise convolutions can be unstable to fine-tune with very small batches. Its gains are reported on ImageNet, not on glyphs.

### [C1-3] A. Dosovitskiy et al., "An image is worth 16x16 words: Transformers for image recognition at scale," in *Proc. ICLR*, 2021.
- Year: 2021 | arXiv:2010.11929
- PDF: Dosovitskiy2021_ViT_16x16_Words.pdf
- Summary: Splits an image into 16×16 patches and runs a pure Transformer over them (ViT). With large-scale pretraining (JFT-300M) it matches or beats CNNs. Without it, it underperforms because it lacks CNN inductive biases.
- Relevance: The architecture under DINO, DINOv2 and CLIP. Its data-hunger argues against training a ViT from scratch on a few hundred Sinhala glyphs.
- Limitation: Very data-hungry when trained from scratch. Fixed patching may also discard fine stroke detail in small (e.g. 64×64) character crops.

### [C1-4] T. Chen, S. Kornblith, M. Norouzi, and G. Hinton, "A simple framework for contrastive learning of visual representations," in *Proc. ICML*, PMLR vol. 119, 2020.
- Year: 2020 | arXiv:2002.05709
- PDF: Chen2020_SimCLR.pdf
- Summary: SimCLR learns representations by pulling two augmented views of an image together, with the NT-Xent loss and a projection head. It shows that the augmentation composition (crop plus colour) and large batches are critical.
- Relevance: The NT-Xent / contrastive objective is a direct alternative to Siamese contrastive or triplet loss. It also suits self-supervised pretraining on unlabelled inscription crops.
- Limitation: Needs large batches or many negatives. Its default augmentations, especially colour jitter, are a poor fit for binary glyphs.

### [C1-5] K. He, H. Fan, Y. Wu, S. Xie, and R. Girshick, "Momentum contrast for unsupervised visual representation learning," in *Proc. IEEE/CVF CVPR*, 2020, pp. 9726–9735.
- Year: 2020 | DOI: 10.1109/CVPR42600.2020.00975 | arXiv:1911.05722
- PDF: He2020_MoCo.pdf
- Summary: MoCo keeps a queue of negatives encoded by a momentum (EMA) encoder. This makes contrastive learning practical with small batches.
- Relevance: Lets contrastive pretraining run on a single GPU, which suits an MSc compute budget. The EMA-teacher idea carries through to DINO.
- Limitation: Many glyph classes look alike. Negatives in the queue may then be false negatives.

### [C1-6] M. Caron et al., "Emerging properties in self-supervised vision transformers," in *Proc. IEEE/CVF ICCV*, 2021, pp. 9630–9640.
- Year: 2021 | DOI: 10.1109/ICCV48922.2021.00951 | arXiv:2104.14294
- PDF: Caron2021_DINO_Emerging_Properties.pdf
- Summary: DINO is self-distillation without labels: a student ViT matches an EMA teacher across multi-crop views. Its attention maps segment objects, and its frozen features work well as k-NN classifiers.
- Relevance: The frozen-feature k-NN protocol is the same as nearest-prototype one-shot classification. DINO attention maps can also be shown next to Grad-CAM.
- Limitation: Pretrained on ImageNet, so it carries no script-specific priors.

### [C1-7] M. Oquab et al., "DINOv2: Learning robust visual features without supervision," *Trans. Mach. Learn. Res. (TMLR)*, 2024.
- Year: 2023 (arXiv) / 2024 (TMLR) | arXiv:2304.07193
- PDF: Oquab2023_DINOv2.pdf
- Summary: Scales DINO/iBOT-style self-supervision to a curated 142M-image set (LVD-142M). It trains a ViT-g with 1B parameters and distils it into ViT-S/B/L. The general-purpose frozen features beat OpenCLIP on most image- and pixel-level benchmarks.
- Relevance: The main foundation-feature baseline: frozen embeddings plus nearest-prototype or linear-probe classification for one-shot glyphs.
- Limitation: Its curated data is natural-image-centric. [C1-15] reports that DINOv2-type features struggle on text-heavy documents.

### [C1-8] O. Siméoni et al., "DINOv3," arXiv:2508.10104, 2025.
- Year: 2025 | arXiv:2508.10104
- PDF: Simeoni2025_DINOv3.pdf
- Summary: Scales SSL further in data and model size. It adds "Gram anchoring" to stop dense features degrading over long training, plus post-hoc steps for resolution, model size and text alignment. It reports state-of-the-art frozen dense features.
- Relevance: The current (2025) successor to DINOv2. Worth a frozen-feature ablation to show the comparison is up to date.
- Limitation: A technical report, not peer-reviewed. Its large models cost a lot to run and its licence terms differ from DINOv2's.

### [C1-9] A. Radford et al., "Learning transferable visual models from natural language supervision," in *Proc. ICML*, PMLR vol. 139, 2021, pp. 8748–8763.
- Year: 2021 | arXiv:2103.00020 | https://proceedings.mlr.press/v139/radford21a.html
- PDF: Radford2021_CLIP.pdf
- Summary: CLIP trains image and text encoders contrastively on 400M image–text pairs. This enables zero-shot classification through text prompts and gives strong transferable image features.
- Relevance: Baseline for both the frozen image embedding and the "zero-shot via text" setting. For Sinhala glyphs the text side is unlikely to help, which is itself a finding worth reporting.
- Limitation: Web-text supervision rarely covers ancient Brahmi-derived scripts, and the image embedding is biased towards semantics over shape.

### [C1-10] X. Zhai, B. Mustafa, A. Kolesnikov, and L. Beyer, "Sigmoid loss for language image pre-training," in *Proc. IEEE/CVF ICCV*, 2023, pp. 11941–11952.
- Year: 2023 | DOI: 10.1109/ICCV51070.2023.01100 | arXiv:2303.15343
- PDF: Zhai2023_SigLIP.pdf
- Summary: SigLIP replaces CLIP's softmax contrastive loss with a pairwise sigmoid loss. This decouples the loss from batch size and improves efficiency and zero-shot accuracy.
- Relevance: An alternative vision-language image encoder for the VLM or zero-shot baseline. The pairwise sigmoid loss is also an alternative Siamese objective.
- Limitation: Same domain gap as CLIP, and no evidence yet on historical scripts.

### [C1-11] T. Raven, A. Matei, and G. A. Fink, "Self-supervised vision transformers for writer retrieval," in *Proc. ICDAR 2024*, LNCS, Springer, 2024, pp. 380–396.
- Year: 2024 | DOI: 10.1007/978-3-031-70536-6_23 | arXiv:2409.00751
- PDF: Raven2024_SSL_ViT_Writer_Retrieval.pdf
- Summary: Trains a ViT self-supervised without labels, extracts local features and aggregates them with VLAD for writer retrieval. Local foreground patch features beat the CLS token. Reported results: 83.1% mAP on Historical-WI and 95.0% mAP on HisIR19, and 98.6% on CVL without fine-tuning.
- Relevance: Strong 2024 evidence that SSL ViTs trained in-domain on historical handwriting work well. It also suggests using foreground patch tokens, not only the CLS token, for glyph embeddings.
- Limitation: The task is writer retrieval, not character classes. Its SSL is trained in-domain on fairly large page collections.

### [C1-12] C. Roman and P. Meyer, "Contrastive-to-self-supervised: A two-stage framework for script similarity learning," arXiv:2603.06180, 2026.
- Year: 2026 | arXiv:2603.06180
- PDF: Roman2026_Script_Similarity_Learning.pdf
- Summary: Stage 1 trains a contrastive teacher on labelled invented alphabets. Stage 2 distils it into a student on historically attested scripts without labels. The abstract reports effective few-shot glyph recognition and meaningful script clustering. The search snippet I saw mentions 20-way 1-shot evaluation and Omniglot.
- Relevance: Very close to the thesis. Contrastive pretraining on Omniglot-like alphabets, then adaptation to an unlabelled historical script, is a plausible pipeline for Sinhala.
- Limitation: A 2026 preprint, not yet peer-reviewed, and Sinhala/Brahmi coverage is not shown in the abstract.

### [C1-13] Y. Shu, L. Han, Z. Li, X. Du, Y. Liu, et al., "Does glyph form date Chinese bronze inscriptions? Controlling for lexicon and medium," arXiv:2612.09105, 2026.
- Year: 2026 | arXiv:2612.09105
- PDF: Shu2026_Glyph_Form_Bronze_Inscriptions.pdf
- Summary: Encodes 18,448 bronze-inscription glyph images with frozen vision models (the search result indicated DINOv2 and CLIP), trains linear probes, and aggregates to vessel-level dates. The apparent gains shrink sharply once the medium (rubbing vs tracing) and simple glyph proportions are controlled. Over eight low-level statistics, embeddings add only +0.8 points.
- Relevance: A cautionary 2026 study of frozen foundation features on inscription glyphs. It shows how confounds such as acquisition medium and aspect ratio can inflate apparent performance, which applies directly to estampage vs photo images of Sinhala inscriptions.
- Limitation: The task is dating, not recognition. Very recent preprint (Dec 2026), and the full author list is longer than shown here.

### [C1-14] G. De Gregorio, A. Fornés, L. Kang, and B. Megyesi, "Unsupervised domain adaptation for symbol spotting in historical encrypted manuscripts," arXiv:2609.07159, 2026.
- Year: 2026 | arXiv:2609.07159
- PDF: DeGregorio2026_UDA_Symbol_Spotting.pdf
- Summary: Spots cipher symbols in handwritten manuscripts using only rendered font glyphs as queries, with no target labels. It uses a joint SimCLR+DANN encoder and retrieval-time style adaptation. It beats zero-shot CLIP and DINOv2 by a large margin (+0.194 P@1 over CLIP ViT-L/14) across 14 pages from 7 collections.
- Relevance: The closest analogue to zero-shot Sinhala recognition from rendered Unicode/font glyphs. It also gives direct evidence that frozen CLIP and DINOv2 lose to domain-adapted contrastive encoders.
- Limitation: A preprint with a small evaluation set (14 pages). Cipher symbols differ from abugida conjuncts.

### [C1-15] J. Baloun, M. Prantl, L. Lenc, J. Martínek, and P. Král, "On self-supervision in historical handwritten document segmentation," *Int. J. Doc. Anal. Recognit. (IJDAR)*, vol. 28, no. 3, pp. 329–344, 2025.
- Year: 2025 | DOI: 10.1007/s10032-025-00538-6 (CC-BY)
- PDF: Baloun2025_Self_Supervision_Historical_Segmentation.pdf (author copy)
- Summary: Surveys and benchmarks SSL for segmenting historical handwritten documents. SSL features work well for most segmentation tasks and are comparable to fine-tuned DiT. Fine-tuning SSL models helps with faint or noisy text. The search snippet I saw says general SSL models such as DINOv2 struggle with text-related tasks.
- Relevance: Peer-reviewed 2025 evidence that general-purpose SSL features need domain adaptation for text and strokes. This supports fine-tuning or in-domain SSL over purely frozen DINOv2.
- Limitation: Segmentation, not character recognition. The datasets are European manuscripts.

---

## C2. Data-scarcity remedies, preprocessing and explainability

### [C2-1] N. Otsu, "A threshold selection method from gray-level histograms," *IEEE Trans. Syst., Man, Cybern.*, vol. 9, no. 1, pp. 62–66, 1979.
- Year: 1979 | DOI: 10.1109/TSMC.1979.4310076
- PDF: no OA PDF
- Summary: Picks a global threshold that maximises between-class variance of the grey-level histogram. It is parameter-free and fast.
- Relevance: The baseline binarization for converting inscription photos or estampages into stroke masks.
- Limitation: A single global threshold fails under uneven illumination, stone texture and shadows, all common in inscription images.

### [C2-2] J. Sauvola and M. Pietikäinen, "Adaptive document image binarization," *Pattern Recognit.*, vol. 33, no. 2, pp. 225–236, 2000.
- Year: 2000 | DOI: 10.1016/S0031-3203(99)00055-2
- PDF: no OA PDF
- Summary: Local adaptive thresholding based on local mean and standard deviation, with parameters k and R. It handles uneven backgrounds better than global methods.
- Relevance: The standard local-threshold baseline. It is likely to beat Otsu on weathered stone or rubbings.
- Limitation: Sensitive to window size and k. It produces noise in textured, low-contrast regions.

### [C2-3] I. Pratikakis, K. Zagoris, X. Karagiannis, L. Tsochatzidis, T. Mondal, and I. Marthot-Santaniello, "ICDAR 2019 competition on document image binarization (DIBCO 2019)," in *Proc. ICDAR*, 2019, pp. 1547–1556.
- Year: 2019 | DOI: 10.1109/ICDAR.2019.00249 | https://vc.ee.duth.gr/dibco2019
- PDF: no OA PDF (dataset available from the competition site)
- Summary: Benchmarks 24 binarization methods on 19th-century handwritten/printed documents and on papyri. It uses F-measure, pseudo-F-measure, PSNR and DRD.
- Relevance: Supplies the standard binarization metrics (FM, pFM, PSNR, DRD) and an ancient-material track (papyri). Useful if the thesis evaluates preprocessing on a small hand-labelled subset.
- Limitation: Ink-on-paper and papyrus differ from carved stone, where strokes are depth or shadow rather than ink.

### [C2-4] M. A. Souibgui, S. Biswas, S. K. Jemni, Y. Kessentini, A. Fornés, J. Lladós, and U. Pal, "DocEnTr: An end-to-end document image enhancement transformer," in *Proc. ICPR*, 2022, pp. 1699–1705.
- Year: 2022 | DOI: 10.1109/ICPR56361.2022.9956101 | arXiv:2201.10252
- PDF: Souibgui2022_DocEnTr.pdf
- Summary: A ViT encoder-decoder with no convolutions that cleans and binarizes degraded machine-printed and handwritten documents. It reports state-of-the-art results on several DIBCO benchmarks. Code is released.
- Relevance: A representative deep binarization/enhancement model to compare against Otsu/Sauvola. It could be fine-tuned on a few annotated inscription masks.
- Limitation: Needs paired clean/degraded training data. Trained on DIBCO (ink), so it may not transfer to stone.

### [C2-5] A. Groleau, K. W. Chee, S. Larson, S. Maini, and J. Boarman, "Augraphy: A data augmentation library for document images," in *Proc. ICDAR 2023*, LNCS, Springer, 2023, pp. 384–401.
- Year: 2023 | DOI: 10.1007/978-3-031-41682-8_24 | arXiv:2208.14558
- PDF: Groleau2023_Augraphy.pdf
- Summary: A Python library of composable document-degradation augmentations (ink bleed, fading, noise, folds, scanner and fax artefacts, dirty rollers, and so on). It can be used both for training augmentation and for building robustness test sets.
- Relevance: A ready-made synthetic degradation pipeline for turning clean rendered Sinhala font glyphs into realistic "aged" training or support images.
- Limitation: Its effects model paper and office artefacts. Stone erosion, lichen and estampage texture need custom operators.

### [C2-6] Z. Yang, D. Peng, Y. Kong, Y. Zhang, C. Yao, and L. Jin, "FontDiffuser: One-shot font generation via denoising diffusion with multi-scale content aggregation and style contrastive learning," in *Proc. AAAI*, vol. 38, no. 7, 2024, pp. 6603–6611.
- Year: 2024 | DOI: 10.1609/aaai.v38i7.28482 | arXiv:2312.12142
- PDF: Yang2024_FontDiffuser.pdf
- Summary: A diffusion-based, image-to-image, one-shot font generator. A Multi-scale Content Aggregation block preserves complex strokes, and a Style Contrastive Refinement module handles large style shifts. State of the art on complex Chinese characters.
- Relevance: Could generate missing Sinhala character classes in an "ancient" style from one reference glyph. This directly addresses class scarcity for one-shot training.
- Limitation: Needs a sizeable font corpus to train. Generated glyphs risk leaking test-style information, and they need careful leakage control (see C3).

### [C2-7] K. Nikolaidou, G. Retsinas, G. Sfikas, and M. Liwicki, "DiffusionPen: Towards controlling the style of handwritten text generation," in *Proc. ECCV 2024*, LNCS, Springer, 2024, pp. 417–434.
- Year: 2024 | DOI: 10.1007/978-3-031-73013-9_24 | arXiv:2409.06065
- PDF: Nikolaidou2024_DiffusionPen.pdf
- Summary: A 5-shot, style-conditioned latent-diffusion handwriting generator. A hybrid metric-learning/classification style encoder captures style. The generated data improves HTR on IAM.
- Relevance: Shows that diffusion-generated samples can measurably improve recognisers in low-data handwriting settings. It is a template for synthetic augmentation experiments.
- Limitation: Built for Latin word images (IAM), not isolated abugida characters, and it needs substantial pretraining data.

### [C2-8] S. M. Pizer et al., "Adaptive histogram equalization and its variations," *Comput. Vis., Graph., Image Process.*, vol. 39, no. 3, pp. 355–368, 1987.
- Year: 1987 | DOI: 10.1016/S0734-189X(87)80186-X
- PDF: no OA PDF
- Summary: The foundational analysis of adaptive histogram equalization (AHE) and its contrast-limited variant (CLAHE), which clips histograms to limit noise amplification.
- Relevance: The standard citation for the CLAHE contrast-enhancement step before binarization or feature extraction on low-contrast stone photos.
- Limitation: The clip limit and tile size need tuning. CLAHE can amplify stone texture.

### [C2-9] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, and D. Batra, "Grad-CAM: Visual explanations from deep networks via gradient-based localization," in *Proc. IEEE ICCV*, 2017, pp. 618–626.
- Year: 2017 | DOI: 10.1109/ICCV.2017.74 | arXiv:1610.02391
- PDF: Selvaraju2017_Grad_CAM.pdf
- Summary: Produces class-discriminative heatmaps by weighting the last convolutional feature maps with pooled gradients. It needs no change to the architecture.
- Relevance: Shows whether the Siamese or CNN model attends to diagnostic strokes or to background stone texture, which works as a shortcut-learning check.
- Limitation: Low resolution, tied to CNN layers (ViTs need adaptation), and its faithfulness is debated.

### [C2-10] L. van der Maaten and G. Hinton, "Visualizing data using t-SNE," *J. Mach. Learn. Res.*, vol. 9, no. 86, pp. 2579–2605, 2008.
- Year: 2008 | https://jmlr.org/papers/v9/vandermaaten08a.html
- PDF: vanderMaaten2008_tSNE.pdf
- Summary: A nonlinear 2-D embedding that preserves local neighbourhoods, using a heavy-tailed Student-t distribution in the low-dimensional space.
- Relevance: Visualises class clustering of the Siamese embeddings vs DINOv2/CLIP embeddings.
- Limitation: Cluster sizes and distances between clusters are not meaningful, and results depend on perplexity and seed. Do not use it for quantitative claims.

### [C2-11] L. McInnes, J. Healy, and J. Melville, "UMAP: Uniform manifold approximation and projection for dimension reduction," arXiv:1802.03426, 2018.
- Year: 2018 | arXiv:1802.03426
- PDF: McInnes2018_UMAP.pdf
- Summary: A manifold-learning reduction built on fuzzy topological representations. It is faster than t-SNE and preserves more global structure.
- Relevance: A complementary embedding visualisation, useful for showing whether confusable character pairs sit close together.
- Limitation: Like t-SNE, it is sensitive to hyperparameters and is still a qualitative tool.

---

## C3. Evaluation and dataset practice

### [C3-1] T. Gebru, J. Morgenstern, B. Vecchione, J. W. Vaughan, H. Wallach, H. Daumé III, and K. Crawford, "Datasheets for datasets," *Commun. ACM*, vol. 64, no. 12, pp. 86–92, 2021.
- Year: 2021 | DOI: 10.1145/3458723 | arXiv:1803.09010
- PDF: Gebru2021_Datasheets_for_Datasets.pdf
- Summary: Proposes a standard question set covering motivation, composition, collection process, preprocessing, uses, distribution and maintenance for documenting datasets.
- Relevance: A template for documenting the new Sinhala inscription character dataset: sources, era, medium, annotator expertise, licensing and cultural-heritage permissions.
- Limitation: A process framework with no enforcement. Some questions need adapting for heritage imagery.

### [C3-2] S. Kapoor and A. Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science," *Patterns*, vol. 4, no. 9, art. 100804, 2023.
- Year: 2023 | DOI: 10.1016/j.patter.2023.100804 | arXiv:2207.07048
- PDF: Kapoor2023_Leakage_Reproducibility_Crisis.pdf
- Summary: Surveys leakage across 17 fields and 329 affected papers. Proposes a taxonomy of 8 leakage types and "model info sheets" for reporting.
- Relevance: Critical for one-shot evaluation. Glyphs from the same inscription, slab, rubbing or augmentation source must not appear in both support and query sets, or in both meta-train and meta-test classes. The same applies to synthetic glyphs generated from test-class references.
- Limitation: Its examples are mostly tabular or scientific ML, so the vision-specific leakage modes need adapting.

### [C3-3] T. G. Dietterich, "Approximate statistical tests for comparing supervised classification learning algorithms," *Neural Comput.*, vol. 10, no. 7, pp. 1895–1923, 1998.
- Year: 1998 | DOI: 10.1162/089976698300017197
- PDF: no OA PDF
- Summary: Analyses Type I error of common tests for comparing classifiers. It recommends McNemar's test, or the 5×2cv paired t-test, and warns against resampled t-tests.
- Relevance: Use McNemar on paired per-query predictions, e.g. Siamese vs DINOv2 on the same test episodes.
- Limitation: Assumes a single dataset. Few-shot episodes from the same pool are not independent.

### [C3-4] J. Demšar, "Statistical comparisons of classifiers over multiple data sets," *J. Mach. Learn. Res.*, vol. 7, pp. 1–30, 2006.
- Year: 2006 | https://jmlr.org/papers/v7/demsar06a.html
- PDF: Demsar2006_Statistical_Comparisons_Classifiers.pdf
- Summary: Recommends the Wilcoxon signed-rank test for two classifiers, and the Friedman test with Nemenyi post-hoc and critical-difference diagrams for several, across multiple datasets.
- Relevance: For comparing about 5 methods (Siamese, ResNet, DINOv2, CLIP, VLM) across settings (N-way, K-shot, scripts/periods), use Friedman/Nemenyi with a CD diagram.
- Limitation: Needs enough datasets or settings (roughly 10 or more) to have statistical power.

### [C3-5] J. Cohen, "A coefficient of agreement for nominal scales," *Educ. Psychol. Meas.*, vol. 20, no. 1, pp. 37–46, 1960.
- Year: 1960 | DOI: 10.1177/001316446002000104
- PDF: no OA PDF
- Summary: Introduces Cohen's κ, chance-corrected agreement between two raters on nominal labels.
- Relevance: Report κ between epigraphist annotators on a double-labelled subset of character crops to establish label reliability, a ceiling for model accuracy.
- Limitation: Two raters only (use Fleiss' κ or Krippendorff's α for more). Sensitive to class prevalence.

### [C3-6] W.-Y. Chen, Y.-C. Liu, Z. Kira, Y.-C. F. Wang, and J.-B. Huang, "A closer look at few-shot classification," in *Proc. ICLR*, 2019.
- Year: 2019 | arXiv:1904.04232
- PDF: Chen2019_Closer_Look_Few_Shot.pdf
- Summary: Shows that simple baselines (pretrain plus a linear or cosine classifier) are competitive with meta-learning when backbones are deep, and that domain shift (e.g. to CUB) hurts meta-learners. It standardises reporting as mean accuracy over 600 episodes with 95% confidence intervals.
- Relevance: Supports including a "frozen backbone plus nearest centroid" baseline. It is also the standard N-way K-shot episode protocol with 95% CIs that the thesis should follow.
- Limitation: Benchmarks are natural images (mini-ImageNet, CUB) and Omniglot, not historical scripts.

### [C3-7] A. Dutta and A. Zisserman, "The VIA annotation software for images, audio and video," in *Proc. 27th ACM Int. Conf. Multimedia*, 2019, pp. 2276–2279.
- Year: 2019 | DOI: 10.1145/3343031.3350535 | arXiv:1904.10699
- PDF: Dutta2019_VIA_Annotation_Software.pdf
- Summary: A lightweight, offline, browser-based annotation tool (a single HTML file) for regions and attributes, from Oxford VGG.
- Relevance: A practical, citable tool for drawing character bounding boxes on inscription photos and storing class labels, with no server needed.
- Limitation: Basic project management and no built-in inter-annotator workflow. (Label Studio and CVAT are alternatives but have no peer-reviewed papers.)

---

## Synthesis and practical recommendations

**1. Backbones.**
- Siamese twin encoder: use an ImageNet-pretrained ResNet-18/50 [C1-1], optionally EfficientNet-B0 [C1-2], trained with contrastive or triplet loss. CNNs keep the stroke-level inductive bias that ViTs lack in small-data regimes [C1-3].
- Frozen foundation baselines: use DINOv2 ViT-S/14 and ViT-B/14 [C1-7] and CLIP ViT-B/32 and ViT-L/14 [C1-9], optionally SigLIP [C1-10] and DINOv3 [C1-8]. Classify by nearest prototype with cosine similarity, plus a linear probe, following the k-NN protocol of DINO [C1-6] and the baseline++ logic of [C3-6].
- What to expect: 2025–2026 evidence suggests frozen general features underperform on text and glyphs [C1-14], [C1-15], and that apparent gains can come from confounds [C1-13].
- Best Siamese variant: initialise the Siamese network from DINOv2 or ResNet and fine-tune. As an ablation, add a SimCLR/MoCo-style self-supervised pretraining stage on unlabelled inscription crops [C1-4], [C1-5], [C1-11], [C1-12].
- Pooling: try mean-pooled foreground patch tokens as well as the CLS token [C1-11].

**2. Preprocessing.** Grayscale, then CLAHE [C2-8], then binarization. Compare Otsu [C2-1], Sauvola [C2-2] and, optionally, a deep enhancer such as DocEnTr [C2-4]. If ground-truth masks exist for a few images, report FM, pFM, PSNR and DRD as in DIBCO [C2-3]. Also keep a grayscale (non-binarized) variant, because stone carvings encode strokes as shading.

**3. Augmentation and synthetic data.**
- Geometric augmentation: small rotation (±10°), affine/elastic warps and erosion/dilation for stroke-width variation. Avoid horizontal flips, which change Sinhala characters.
- Photometric and degradation augmentation: Augraphy-style noise, fading, blur and texture overlays [C2-5].
- Synthetic support set: render Sinhala Unicode fonts and degrade them. This also gives a "zero-shot from font" setting in the spirit of [C1-14].
- Optional generation: if time allows, one-shot diffusion glyph generation [C2-6], [C2-7].
- Leakage rule: keep all synthetic data for test classes out of training [C3-2].

**4. Explainability and visualisation.** Grad-CAM on the CNN/Siamese encoder [C2-9] (and DINO attention maps [C1-6]) to check attention to strokes rather than background. Use t-SNE [C2-10] and UMAP [C2-11] for qualitative embedding comparison only.

**5. Evaluation protocol and statistics.**
- Splits: partition by character class for meta-train vs meta-test, and also by inscription or source, so that no inscription contributes to both support and query sets, and no augmentation or synthetic sample derived from a test image reaches training [C3-2].
- Episodes: report N-way 1-shot and 5-shot accuracy as the mean over at least 600 random episodes with 95% CIs [C3-6]. Use fixed episode seeds shared across all methods so comparisons are paired.
- Tests: McNemar on paired query predictions [C3-3]. Use Wilcoxon signed-rank for two methods across settings, and Friedman plus Nemenyi with a critical-difference diagram for all methods [C3-4].
- Labels: double-annotate about 10–20% of crops and report Cohen's κ [C3-5]. Annotate in VIA [C3-7].
- Documentation: publish a datasheet for the dataset [C3-1].
