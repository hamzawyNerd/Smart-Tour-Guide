# P2 — Hieroglyph recognition

This module recognizes pharaonic names from cartouches using a two-stage pipeline:

1. Stage 1 detects the cartouche region in the input image and crops it.
2. Stage 2 detects glyphs inside that crop, orders the signs spatially, and maps the ordered signs to a pharaoh name.

The pipeline scripts use upstream YOLOv5 modules, which are intentionally not included in this repository. To run the integrated example, install the upstream YOLOv5 dependencies, add an upstream YOLOv5 checkout to `PYTHONPATH`, then run `python pipeline_full.py` from `pipeline/`; the script prompts for an image path. The compact stage checkpoints are stored under `pipeline/runs/train/` at the paths expected by the scripts.

## Model checkpoints and metrics

The following checkpoints are the ones referenced by the project pipeline defaults. Both are under 50 MB and are included for inference. Original training datasets and the other training artifacts are not included; `hData/` is retained as requested.

| Stage | Run | Checkpoint | Size (bytes) | Epochs | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Cartouche region detector | `train/exp7` | `pipeline/runs/train/exp7/weights/best.pt` | 4,234,877 | 200 | 0.93482 | 0.98914 | 0.97479 | 0.70654 |
| Glyph detector and ordering | `train/exp8` | `pipeline/runs/train/exp8/weights/best.pt` | 3,959,997 | 200 | 0.96 | 0.95834 | 0.99023 | 0.68262 |

Metrics are copied exactly from the final rows of the corresponding `results.csv` files. The pipeline uses the checkpoint's stored class names when decoding detections.

The `exp8` checkpoint stores 18 glyph labels. Its original dataset YAML (`/content/datasets/hamza_2-3/data.yaml`) is not included, and its stored labels do not exactly match the class lists in `data_4.yaml` or `data_5.yaml`; verify the mapping before retraining.

## Dataset YAML files and class lists

The YAML files are retained from the original project. Their paths refer to the original Colab environment (including `/content/datasets`) and relative Colab dataset folders; update the paths to valid local dataset locations before rerunning training or inference.

### `data_1.yaml`

```yaml
names:
- cartouche
```

### `data_2.yaml`

```yaml
names:
- a
- n
- s
- u
```

### `data_3.yaml`

```yaml
names: ['cartouche']
```

### `data_4.yaml`

```yaml
names: ['Heliopolis', 'Imn', 'Maat', 'Mn', 'Mry', 'Ms-Sw', 'Phty', 'R', 'Ruler of', 'Wsr', 'a', 'i', 'm', 'ms', 'n', 's', 'sw', 'u', 'w', 'wn']
```

### `data_5.yaml`

```yaml
names:
- Heliopolis
- Imn
- Maat
- Mn
- Mry
- Ms-Sw
- Phty
- R
- Ruler of
- Wsr
- i 
- ms
- n 
- s
- sw
- w 
- wn
```

## Contents

- `pipeline/` contains the project-owned detection and translation scripts, the five YAML files, and the two selected checkpoints.
- `notebooks/` contains the project notebooks.
- `hData/` contains the included hieroglyph data.
- `examples/runs/` contains 10 detect-run and 10 train-run examples, including weak or missed detections; the remaining run folders are omitted.

When running a notebook from `notebooks/`, add `../pipeline/` to Python's import path so its script imports resolve after the reorganization.

No YOLOv5 library files or training script are included.
