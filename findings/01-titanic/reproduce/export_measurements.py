"""Export the patch and dark-mark tests as CSV to a user-selected directory.

Usage: python3 export_measurements.py inputs/17921u.tif inputs/palmer950.jpg OUTPUT_DIRECTORY
"""
import csv
from pathlib import Path
import runpy
import sys
import cv2
import numpy as np
from fine_marks import dark_marks

target = Path(sys.argv.pop())
target.mkdir(parents=True, exist_ok=True)
comparison = runpy.run_path(str(Path(__file__).with_name("compare.py")))
a, b = comparison["a"], comparison["b"]
corr = comparison["corr"]
with (target / "patch-correlations.csv").open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["region", "x", "y", "zero_shift", "shift_minus_50", "shift_plus_50"])
    for region, rows in [("sky", [210, 260]), ("sea", [410, 470, 530])]:
        for y in rows:
            for x in range(75, 800, 90):
                tile = a[y:y+40, x:x+70]
                scores = [corr(tile, b[y:y+40, x+dx:x+70+dx]) for dx in (0, -50, 50)]
                writer.writerow([region, x, y, *[f"{s:.6f}" for s in scores]])

with (target / "mark-comparisons.csv").open("w", newline="") as marks_file, \
     (target / "mark-controls.csv").open("w", newline="") as controls_file:
    flags = csv.writer(marks_file, lineterminator="\n")
    controls = csv.writer(controls_file, lineterminator="\n")
    flags.writerow(["region", "smithsonian_x", "smithsonian_y", "aligned_match"])
    controls.writerow(["region", "horizontal_offset", "matched_marks", "eligible_marks"])
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    for region, top, bottom, right in [("sky", 285, 323, 630), ("sea", 405, 600, 865)]:
        marks = dark_marks(comparison["si"], top, bottom, right)
        other = dark_marks(comparison["registered"], top, bottom, right)
        nearby = cv2.dilate(other.astype(np.uint8), kernel).astype(bool)
        y, x = np.where(marks)
        inside = (x > 94) & (x < right - 35)
        y, x = y[inside], x[inside]
        for xx, yy in zip(x, y):
            flags.writerow([region, xx, yy, int(nearby[yy, xx])])
        for offset in [*range(-28, -7), *range(8, 29)]:
            controls.writerow([region, offset, int(nearby[y, x+offset].sum()), len(x)])
