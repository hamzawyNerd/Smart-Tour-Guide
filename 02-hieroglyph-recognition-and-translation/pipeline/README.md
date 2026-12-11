# Pipeline scripts

These are project-owned YOLOv5-based experiments. The upstream YOLOv5 library is required at runtime but is not included here.

| Old name | New name | What it does |
|---|---|---|
| `detectBeforeCar.py` | `stage1_detect_cartouche.py` | Runs the cartouche detector and saves the detected region as `roi.jpg`. |
| `before.py` | `stage1_crop_region.py` | Detects the largest region of interest and saves it for the next stage. |
| `detectAfterCar.py` | `stage2_order_glyphs.py` | Uses vertical-position and overlap logic to order detected labels into a string. |
| `detectAfterCar2.py` | `stage2_order_glyphs_v2.py` | Orders glyph detections into a raw reading and writes the result to `king.txt`. |
| `after.py` | `stage2_detect_and_match.py` | Detects glyphs in an ROI and maps the result to the closest predefined name. |
| `D.py` | `stage2_detect_sort_print.py` | Orders detected labels spatially and prints a reconstructed string. |
| `full.py` | `pipeline_full.py` | Runs the two-stage image-to-name pipeline and prints the reconstructed name. |
| `full_2.py` | `pipeline_full_v2.py` | Two-stage variant that orders glyph detections and writes the result to `king.txt`. |
| `full_3.py` | `pipeline_full_v3.py` | First-stage detector that extracts and saves a resized region as `sec_roi.jpg`. |
| `full_4.py` | `pipeline_full_v4.py` | Second-stage detector that orders glyph labels from an ROI into a text reading. |
| `final.py` | `pipeline_final.py` | Crops the largest detected region, then detects and orders glyph labels into a reading. |
| `new 1.py` | `pipeline_combined.py` | Integrates the two detection stages and prints the resulting name. |
