# P1 companion services

This folder contains only the Smart Tour Guide server-side scripts. The upstream YOLOv5 library is intentionally not vendored here; the hieroglyph translation service imports the P2 pipeline and requires an external YOLOv5 checkout on `PYTHONPATH`.

The translation service uses the compact project checkpoints at `02-hieroglyph-recognition-and-translation/pipeline/runs/train/exp7/weights/best.pt` (cartouche detection) and `02-hieroglyph-recognition-and-translation/pipeline/runs/train/exp8/weights/best.pt` (glyph detection), along with the project dataset YAML files under `02-hieroglyph-recognition-and-translation/pipeline/`. Update YAML dataset paths before rerunning; the full training datasets are not included.

Run each service from this directory in a separate terminal:

| Script | Service |
|---|---|
| `time_server.py` | Sends the current time on port 5000. |
| `voice_assistant_server.py` | Processes a voice recording on port 5001. |
| `hieroglyphic_translation.py` | Runs the P2 glyph pipeline on port 5002; requires upstream YOLOv5 and its dependencies. |
| `QR_server.py` | Reads a QR code from an image on port 5003. |
| `capture_server.py` | Receives and saves an image on port 5004. |

Before starting the QR and voice services, create a `tmp/` directory; create `saved_pictures/` before starting the capture service. Configure the glasses' server IP to match the host machine. The firmware's Wi-Fi values are placeholders and must be set locally; do not commit personal credentials.

The provided project checkpoints are not pretrained YOLOv5 downloads. No pretrained downloads or upstream YOLOv5 source files are included in this repository.
