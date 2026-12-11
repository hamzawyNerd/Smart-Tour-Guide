"""Hieroglyphic cartouche reader: two-stage demo for the Smart Tour Guide project."""

import re
import urllib.request
from pathlib import Path

import gradio as gr
import numpy as np
from PIL import Image
import yolov5

RAW = ("https://raw.githubusercontent.com/hamzawyNerd/Smart-Tour-Guide/main/"
       "02-hieroglyph-recognition-and-translation/pipeline/runs/train")
STAGE1_URL = RAW + "/exp7/weights/best.pt"
STAGE2_URL = RAW + "/exp8/weights/best.pt"


def fetch(url, dest):
    path = Path(dest)
    if not path.exists() or path.stat().st_size < 1024:
        urllib.request.urlretrieve(url, path)
    return str(path)


stage1 = yolov5.load(fetch(STAGE1_URL, "/tmp/stage1_cartouche.pt"))
stage2 = yolov5.load(fetch(STAGE2_URL, "/tmp/stage2_glyphs.pt"))
for model in (stage1, stage2):
    model.conf = 0.25
    model.iou = 0.45
    model.agnostic = False
    model.multi_label = False
    model.max_det = 500


def largest_box(result):
    boxes = result.xyxy[0].cpu().numpy()
    if len(boxes) == 0:
        return None
    areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    return boxes[int(areas.argmax())][:4]


def order_signs(result, tolerance=8.0):
    boxes = result.xyxy[0].cpu().numpy()
    if len(boxes) == 0:
        return []
    rows = sorted(boxes.tolist(), key=lambda b: b[1])
    groups = []
    for b in rows:
        label = result.names[int(b[5])]
        if groups and abs(b[1] - groups[-1]["y"]) <= tolerance and b[0] > groups[-1]["x2"]:
            groups[-1]["label"] = groups[-1]["label"] + " " + label
            groups[-1]["x2"] = b[2]
            continue
        groups.append({"label": label, "y": b[1], "x2": b[2]})
    return groups


def read_cartouche(image):
    if image is None:
        return "Upload a photo of a cartouche.", None, ""
    if isinstance(image, np.ndarray):
        pil = Image.fromarray(image.astype("uint8")).convert("RGB")
    else:
        pil = image.convert("RGB")

    box = largest_box(stage1(pil))
    if box is None:
        return "No cartouche detected in this image.", None, ""

    x1, y1, x2, y2 = [max(0, int(round(float(v)))) for v in box]
    crop = pil.crop((x1, y1, x2, y2))

    result = stage2(crop)
    if len(result.xyxy[0]) == 0:
        result = stage2(crop.resize((86, 155), Image.LANCZOS))
    if len(result.xyxy[0]) == 0:
        return "Cartouche found, but no signs were detected inside it.", crop, ""

    groups = order_signs(result)
    reading = " ".join(g["label"] for g in groups)
    name = re.sub(r"[^A-Za-z]", "", reading)
    annotated = Image.fromarray(result.render()[0][:, :, ::-1])
    headline = "Royal name: " + name.upper() if name else "Signs detected, no name reconstructed."
    return headline, annotated, reading


demo = gr.Interface(
    fn=read_cartouche,
    inputs=gr.Image(type="numpy", label="Photo of a cartouche"),
    outputs=[
        gr.Textbox(label="Reconstructed royal name"),
        gr.Image(label="Detected cartouche"),
        gr.Textbox(label="Signs in reading order"),
    ],
    title="Hieroglyphic cartouche reader",
    description=(
        "Stage 1 finds the royal cartouche in a photograph. Stage 2 detects and orders the signs "
        "inside it and reconstructs the royal name. Part of the Smart Tour Guide graduation project."
    ),
)

demo.launch()
