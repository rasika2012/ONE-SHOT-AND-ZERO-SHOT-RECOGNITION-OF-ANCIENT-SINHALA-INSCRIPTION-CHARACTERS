# sinhala_fsl: few-shot recognition of ancient Sinhala inscription characters

This is the research code for the MSc thesis (see `../PLAN.md` §4). It compares Siamese / metric-learning
networks with pixel template matching, frozen ImageNet CNNs and frozen DINOv2/CLIP features. All
methods use **identical, saved N-way K-shot episodes**. The pipeline is tested on Omniglot now.
Sinhala inscription crops and chart/font template sets load through the same interfaces.

## Setup (macOS / Apple Silicon; CPU or MPS, no CUDA needed)

```bash
cd code
python3 -m venv .venv            # Python >= 3.10 (built and tested with 3.14)
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e .       # installs the `sinhala_fsl` package (src layout)
.venv/bin/pip install open_clip_torch   # optional, enables the clip_b32 / clip_l14 baselines
source .venv/bin/activate
pytest -q                        # fast and offline: synthetic data only
```

The first run downloads Omniglot from Hugging Face (`dpdl-benchmark/omniglot`, ~20 MB) into the HF cache
and model weights through timm. If HF fails, the loader falls back to `torchvision.datasets.Omniglot`,
which downloads into `code/data_cache/`.

## Layout

```
src/sinhala_fsl/
  data/base.py            ImageRecords: labels, groups (e.g. source_inscription), metadata, lazy PIL loading
  data/omniglot.py        HF dpdl-benchmark/omniglot (train = 964 base classes, test = 659 novel classes); torchvision fallback
  data/folder.py          folder + metadata CSV (path,class,era,source_inscription,degradation), or ImageFolder
  data/templates.py       template CSV (path,letter,era) for chart/font one-shot support sets
  data/registry.py        config-driven base/novel splits
  episodes.py             fixed-seed N-way K-shot Q-query episodes; group constraints; cross-domain episodes; JSON I/O
  models/template_matching.py   NCC on resized grayscale (baseline)
  models/frozen.py        timm resnet18/50, DINOv2 ViT-S/B (224 px), open_clip CLIP (optional)
  models/siamese.py       backbone + projection head, L2-normalised embeddings
  losses.py               contrastive, triplet (semi-hard mining), ArcFace (implemented here)
  classify.py             nearest-prototype classifier (cosine / L2)
  evaluate.py             runs a method over episodes: mean acc ± 95% CI, top-k, per-query correctness
  train.py                PK-batch training on base classes, episodic validation on held-out base classes
  stats.py                mean ± 1.96·std/√n, bootstrap CI, McNemar
scripts/  make_episodes.py, eval_baselines.py, train_siamese.py
configs/  example YAMLs (Omniglot: contrastive / triplet / ArcFace; Sinhala folder template)
tests/    pytest unit tests
episodes/ saved episode JSON files (git-ignored; regenerate them deterministically from the seed)
```

## Commands

```bash
# 1. Make the shared episodes (eval_baselines also creates them automatically if missing)
python scripts/make_episodes.py --dataset omniglot --n-way 5 --k-shot 1 --episodes 600

# 2. Baselines on Omniglot (E1); the episode count is a CLI argument
python scripts/eval_baselines.py --episodes 600 --settings 5w1s,5w5s,20w1s \
    --methods template,resnet18,dinov2_s          # add resnet50,dinov2_b,clip_b32 as needed

# 3. Train a Siamese network on base classes, then evaluate on the same episodes
python scripts/train_siamese.py --config configs/siamese_contrastive_omniglot.yaml
python scripts/train_siamese.py --config configs/siamese_triplet_omniglot.yaml --set optim.epochs=2
python scripts/eval_baselines.py --methods "" --siamese-ckpt ../experiments/siamese_contrastive_omniglot/best.pt \
    --episodes 600 --settings 5w1s,5w5s,20w1s
```

Paired comparison of two methods on identical queries:

```python
import json
from sinhala_fsl.evaluate import flat_correct
from sinhala_fsl.stats import mcnemar
a = json.load(open("../experiments/E1_baselines_omniglot/dinov2_s__5w1s.json"))
b = json.load(open("../experiments/E1_baselines_omniglot/resnet18__5w1s.json"))
print(mcnemar(flat_correct(a), flat_correct(b)))
```

## Where results go

Everything is written under `../experiments/` (the project-level folder, outside `code/`):

- `../experiments/E1_baselines_<dataset>/<method>__<setting>.json`: summary plus per-episode predictions and per-query correctness
- `../experiments/E1_baselines_<dataset>/summary.csv` and `summary.md`: the result table (accuracy ± 95% CI, top-5)
- `../experiments/<run_name>/`: `config.yaml`, `train_log.json`, `best.pt`, `last.pt` for training runs

## Plugging in the Sinhala data

**Inscription crops.** Put the crops anywhere, for example `../data/processed/crops/`, and write a CSV:

```
path,class,era,source_inscription,degradation
crops/ins012_0001.png,ka,E2,IC-I-12,2
crops/ins012_0002.png,ga,E2,IC-I-12,1
```

- `path` is relative to the CSV's folder.
- `class` is the character label. Use one stable transliteration scheme and reuse it in the template CSV.
- `source_inscription` becomes the **group** for leakage control:
  - `--group-mode class`: a query never shares an inscription with a support crop of its own class.
  - `--group-mode episode`: a query never shares an inscription with *any* support crop in the episode.
- The base/novel class split is set by `novel_fraction` + `split_seed`, or by an explicit `novel_classes` list in the config.

```bash
python scripts/make_episodes.py --dataset folder --csv ../data/processed/crops.csv \
    --split novel --n-way 5 --k-shot 1 --q-query 5 --episodes 600 --group-mode class
python scripts/train_siamese.py --config configs/siamese_contrastive_sinhala.yaml
python scripts/eval_baselines.py --dataset folder --csv ../data/processed/crops.csv --q-query 5
```

Note that `eval_baselines.py` does not apply group constraints yet; it makes plain episodes. For grouped
evaluation, make the episodes with `make_episodes.py` and evaluate them with `evaluate.evaluate_episodes`.

**Chart / font templates (RQ6, one-shot from templates only).** Write a CSV with the columns `path,letter,era`,
where `letter` uses the same labels as the crop `class` column. Then make cross-domain episodes (support =
templates, query = real crops):

```bash
python scripts/make_episodes.py --dataset folder --csv ../data/processed/crops.csv --split all \
    --template-csv ../data/processed/chart_templates.csv --template-era E2 --n-way 5 --k-shot 1 --q-query 5
```

Evaluate them with `evaluate_episodes(method, query_ds=crops, episodes, support_ds=templates)`.

## Conventions

- Preprocessing: grayscale; **no horizontal flips** (a flip changes the letter); rotation ±10° and optional elastic warp for training.
- Report N-way K-shot accuracy as mean ± 1.96·std/√n over ≥600 episodes. Use the same episode files for every method.
- Treat downloaded datasets and weights as data only. Weights load from safetensors through timm/HF.
