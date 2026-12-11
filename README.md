# Hieroglyphic Cartouche Reader

This project reads a royal cartouche from a photograph of a hieroglyphic inscription and reconstructs the royal name. It is part of the Smart Tour Guide graduation project at Kafrelsheikh University and is the author's main research direction.

**Scope of this repository.** Smart Tour Guide is a six-module graduation project built by a team. This repository documents the whole system. The hieroglyph module is the author's own work and the subject of this page and of his ongoing research; the other five modules are included for completeness and described briefly at the end.

## Demo and video

**[Showcase page](https://mahmoud15-9-hieroglyph-cartouche-reader.static.hf.space)**.

Explainer video: [Translating hieroglyphs using AI](https://youtu.be/0jjeC9MCh3U).

Live demo: https://smart-tour-guide-8hujrrforah9odnt7qi6dj.streamlit.app

## Results

| Stage | Model | Epochs | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---:|---:|---:|---:|---:|
| Stage 1 — cartouche detector | YOLOv5n | 200 | 0.935 | 0.989 | 0.975 | 0.707 |
| Stage 2 — glyph detector | YOLOv5n | 200 | 0.960 | 0.958 | 0.990 | 0.683 |

These are the final rows of each run's `results.csv`.

## How it works

1. **Cartouche detection:** Stage 1 detects candidate regions, selects the largest detected box as the cartouche, and crops it.
2. **Glyph detection and reading:** Stage 2 detects the signs inside that crop, sorts them by vertical position, and merges signs that lie on the same line and to the right of the previous sign. The resulting reading has non-letter characters stripped to produce the royal name.

**Worked example:** `N5 = R`, `F31 = MS`, `S29 = S`, `M23 = SW`, `G43 = W`; this ordered sign reading spells **Ramesses**.

## Why cartouches first

A cartouche is a bounded, well-defined sub-problem: a small set of royal names, a documented sign inventory, and a clear reading order. That makes it possible to build and measure a complete pipeline end to end before scaling to full inscriptions. This is the first step, not the limit of the work.

## Next steps

Planned work:

- Extend reading beyond cartouches to full inscriptions.
- Establish a reproducible evaluation set.
- Develop multilingual output, including Arabic.

## How to run it

### Run the demo locally

    pip install -r demo/streamlit/requirements.txt
    streamlit run demo/streamlit/app.py

The app downloads the two checkpoints on first run and needs no dataset.

### Run the pipeline locally

The pipeline scripts are modifications of YOLOv5's `detect.py`. Clone [Ultralytics YOLOv5](https://github.com/ultralytics/yolov5), install its dependencies, and copy the contents of [02-hieroglyph-recognition-and-translation/pipeline/](02-hieroglyph-recognition-and-translation/pipeline/) into the YOLOv5 checkout root. Keep that checkout root on Python's import path for the upstream `models` and `utils` modules.

Download the stage-1 checkpoint from [pipeline/runs/train/exp7/weights/best.pt](02-hieroglyph-recognition-and-translation/pipeline/runs/train/exp7/weights/best.pt) to `runs/train/exp7/weights/best.pt` in the YOLOv5 checkout. Download the stage-2 checkpoint from [pipeline/runs/train/exp8/weights/best.pt](02-hieroglyph-recognition-and-translation/pipeline/runs/train/exp8/weights/best.pt) to `runs/train/exp8/weights/best.pt`.

Run `python pipeline_full.py` from the checkout root with its default arguments; it prompts for the input image path. Its default stage-1 and stage-2 dataset YAMLs are `data_3.yaml` and `data_4.yaml`, and its default checkpoint paths are the two paths above. The original YAML dataset paths point to `/content/datasets` and must be changed before rerunning with local data.

## Repository layout

### Hieroglyph recognition and translation

[02-hieroglyph-recognition-and-translation/](02-hieroglyph-recognition-and-translation/) contains the main project work:

- [pipeline/](02-hieroglyph-recognition-and-translation/pipeline/) has the twelve project scripts and their old-to-new names and descriptions in [pipeline/README.md](02-hieroglyph-recognition-and-translation/pipeline/README.md). The integrated variants include `pipeline_full.py`, `pipeline_full_v2.py`, `pipeline_combined.py`, and `pipeline_final.py`; the separate stages include `stage1_crop_region.py` and `stage2_detect_and_match.py`. The five `data_*.yaml` files retain the class lists and original paths; update those `/content/datasets` paths before rerunning with local data. The two included checkpoints are `runs/train/exp7/weights/best.pt` (cartouche detector) and `runs/train/exp8/weights/best.pt` (glyph detector). Upstream YOLOv5 files and training scripts are not included.
- [notebooks/](02-hieroglyph-recognition-and-translation/notebooks/) contains `scenarioForGlyph.ipynb`, `unifiedHeroTrans.ipynb`, and `tstScenario.ipynb`.
- [hData/](02-hieroglyph-recognition-and-translation/hData/) contains the included hieroglyph data.
- [examples/runs/](02-hieroglyph-recognition-and-translation/examples/runs/) contains 10 detect-run and 10 train-run example images, including weak or missed detections; the other run folders are omitted.
- The full training datasets are not included. The two compact inference checkpoints are the selected models from the stage-1 and stage-2 runs.

### Supporting modules

The remaining modules are supporting parts of the Smart Tour Guide graduation project:

| Module | Contents and how to run |
|---|---|
| [01 — Smart glasses hardware](01-smart-glasses-hardware/) | MaixDuino/K210 firmware, an ESP32 Wi-Fi module, camera, LCD, microphone and speaker/audio circuitry, LiPo battery, and 3D-printed frame parts. Upload firmware using MaixPy IDE. The curated firmware subset omits the original `multimedia/` assets referenced by `main.py`; restore them under `/sd/multimedia/` on the device. Set Wi-Fi placeholders locally and configure the server IP. Companion services and ports 5000–5004 are documented in [servers/README.md](01-smart-glasses-hardware/servers/README.md); the upstream YOLOv5 library is external.
| [03 — Pharaoh face recognition](03-pharaoh-face-recognition/) | `main.ipynb` demonstrates the recognition workflow. The unpublished `pharaohs_dataset/` and `test_data/` image sets are not included; obtain them from the author before running the notebook.
| [04 — Landmark recognition](04-landmark-recognition/) | Documented module; its code is not included yet. See [README.md](04-landmark-recognition/README.md).
| [05 — Voice assistant](05-voice-assistant/) | Desktop voice assistant with speech, translation, web search, and related services. Run `python main.py` from this folder with the required packages and supported speech services. `OPENWEATHER_API_KEY` enables weather queries; optional `STG_EGYPTIAN_MUSEUM_IMAGE` points to a local museum image, and music playback looks in the current user's Music folder.
| [06 — Sign-language translation](06-sign-language-translation/) | Webcam hand-sign classification using the included model and labels. Run `python test.py` from this folder with a camera and the required Python packages. The large sign-language image dataset is not included.

**Team:** STG Team — Faculty of Artificial Intelligence, Kafrelsheikh University.

## Data availability

The full training datasets and pharaoh image set are not included in this repository. They are available from the author on request for research use; the small `hData/` subset remains included.

## References

Work this project depends on, plus the standard references for the sign inventory and the vocabulary.

**Framework**

- Ultralytics YOLOv5. https://github.com/ultralytics/yolov5 (AGPL-3.0). Every script in `pipeline/` is derived from YOLOv5's `detect.py`.

**Sign inventory**

- Gardiner, Alan H. *Egyptian Grammar: Being an Introduction to the Study of Hieroglyphs*, 3rd edition. Oxford: Griffith Institute, 1957.
- The Unicode Consortium. *The Unicode Standard*, Chapter 11: Egyptian Hieroglyphs. https://www.unicode.org/versions/Unicode18.0.0/core-spec/chapter-11/
- The Unicode Consortium. UTS #57: Conveying Egyptian Hieroglyphs. https://www.unicode.org/reports/tr57/

**Vocabulary and corpora**

- *Ancient Egyptian Dictionary* (AED), compiled by Simon D. Schweitzer from the database of the project "Strukturen und Transformationen des Wortschatzes der ägyptischen Sprache", Berlin-Brandenburgische Akademie der Wissenschaften. https://simondschweitzer.github.io/aed/ (CC BY-SA 4.0).
- *Thesaurus Linguae Aegyptiae*, Berlin-Brandenburgische Akademie der Wissenschaften and Sächsische Akademie der Wissenschaften zu Leipzig. https://aaew.bbaw.de/thesaurus-linguae-aegyptiae
- *Ramses Online*, Université de Liège. https://ramses.ulg.ac.be
- *Trismegistos*. https://www.trismegistos.org
- *Thot Sign List*. https://thotsignlist.org

## License

The detection pipeline is derived from Ultralytics YOLOv5 and is therefore licensed AGPL-3.0; the data, trained weights and media are CC BY 4.0. See [LICENSE-CODE](LICENSE-CODE) for the code license and [LICENSE](LICENSE) for the data, weights, and media license.
