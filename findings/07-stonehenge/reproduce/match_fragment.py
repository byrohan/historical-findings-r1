"""Test the photographed fragment against each filmed rod. Write scores as CSV."""
import csv
import sys
from pathlib import Path
import cv2
import numpy as np

archive = Path(__file__).resolve().parents[1] / "evidence" / "profiles.npz"
names = ["rear", "middle", "front"]


def smooth(values):
    return cv2.GaussianBlur(values[None, :], (0, 0), 4)


def best_score(rod, fragment):
    film = smooth(rod)[:, 15:-15]
    scores = []
    for width in [115, 130, 145, 160, 175]:
        resized = cv2.resize(fragment[None, :], (width, 1), interpolation=cv2.INTER_AREA)
        template = smooth(resized[0])
        for candidate in (template, template[:, ::-1]):
            scores.append(cv2.matchTemplate(film, candidate, cv2.TM_CCOEFF_NORMED).max())
    return max(scores)


writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["channel", "strip_start", "strip_stop", "seconds", *names, "highest"])
with np.load(archive, allow_pickle=False) as data:
    for channel, label in enumerate(["brightness", "red_minus_blue"]):
        for bounds, fragment in zip(data["strips"], data["reference"]):
            for time, rods in zip(data["times"], data["film"]):
                scores = [best_score(rod[channel], fragment[channel]) for rod in rods]
                writer.writerow([label, *bounds, time, *[f"{s:.5f}" for s in scores],
                                 names[int(np.argmax(scores))]])
