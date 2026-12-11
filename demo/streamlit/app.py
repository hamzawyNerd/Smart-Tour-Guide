"""Streamlit demo for the hieroglyphic cartouche reader."""

import re
import urllib.request
from pathlib import Path

import streamlit as st
from PIL import Image, ImageDraw
import torch

RAW = ("https://raw.githubusercontent.com/hamzawyNerd/Smart-Tour-Guide/main/"
       "02-hieroglyph-recognition-and-translation/pipeline/runs/train")
STAGE1_URL = RAW + "/exp7/weights/best.pt"
STAGE2_URL = RAW + "/exp8/weights/best.pt"


def _fetch(url, dest):
    path = Path(dest)
    if not path.exists() or path.stat().st_size < 1024:
        urllib.request.urlretrieve(url, path)
    return str(path)


_orig_load = torch.load


def _load(*args, **kwargs):
    kwargs.setdefault("weights_only", False)
    return _orig_load(*args, **kwargs)


torch.load = _load


@st.cache_resource(show_spinner="Loading the two models...")
def load_models():
    m1 = torch.hub.load("ultralytics/yolov5:v7.0", "custom", path=_fetch(STAGE1_URL, "/tmp/stage1_cartouche.pt"), source="github", trust_repo=True)
    m2 = torch.hub.load("ultralytics/yolov5:v7.0", "custom", path=_fetch(STAGE2_URL, "/tmp/stage2_glyphs.pt"), source="github", trust_repo=True)
    for m in (m1, m2):
        m.conf = 0.25
        m.iou = 0.45
        m.agnostic = False
        m.multi_label = False
        m.max_det = 500
    return m1, m2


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


def draw_boxes(image, result):
    out = image.copy()
    draw = ImageDraw.Draw(out)
    for row in result.xyxy[0].cpu().numpy().tolist():
        x1, y1, x2, y2 = row[:4]
        draw.rectangle([x1, y1, x2, y2], outline=(255, 60, 60), width=2)
        draw.text((x1 + 2, max(0, y1 - 11)), result.names[int(row[5])], fill=(255, 60, 60))
    return out


st.set_page_config(page_title="Hieroglyphic cartouche reader", layout="centered")
st.title("Hieroglyphic cartouche reader")
st.write(
    "Stage 1 finds the royal cartouche in a photograph of a hieroglyphic inscription. "
    "Stage 2 detects the signs inside it, orders them into reading sequence and reconstructs "
    "the royal name. Part of the Smart Tour Guide graduation project."
)

uploaded = st.file_uploader("Upload a photo of a hieroglyphic inscription (the cartouche will be found automatically)", type=["jpg", "jpeg", "png"])

if uploaded is None:
    st.info("Upload a photo of the inscription to run the pipeline.")
else:
    pil = Image.open(uploaded).convert("RGB")
    stage1, stage2 = load_models()
    with st.spinner("Running stage 1..."):
        box = largest_box(stage1(pil))
    if box is None:
        st.warning("No cartouche detected in this image.")
    else:
        x1, y1, x2, y2 = [max(0, int(round(float(v)))) for v in box]
        crop = pil.crop((x1, y1, x2, y2))
        with st.spinner("Running stage 2..."):
            result = stage2(crop)
            if len(result.xyxy[0]) == 0:
                result = stage2(crop.resize((86, 155), Image.LANCZOS))
        if len(result.xyxy[0]) == 0:
            st.warning("Cartouche found, but no signs were detected inside it.")
            st.image(crop, caption="Detected cartouche")
        else:
            groups = order_signs(result)
            non_phonetic = {"Ruler of", "Heliopolis"}
            titles = [g["label"] for g in groups if g["label"] in non_phonetic]
            phonetic = [g["label"] for g in groups if g["label"] not in non_phonetic]
            reading = " · ".join(g["label"] for g in groups)
            name = re.sub(r"[^A-Za-z]", "", "".join(phonetic)).upper()
            st.subheader("Royal name: " + name if name else "Signs detected")
            if titles:
                st.caption("Titles and epithets in the cartouche: " + ", ".join(titles))
            col1, col2 = st.columns(2)
            with col1:
                st.image(crop, caption="Detected cartouche")
            with col2:
                st.image(draw_boxes(crop, result), caption="Signs in reading order")
            st.write("Signs in reading order: " + reading)
