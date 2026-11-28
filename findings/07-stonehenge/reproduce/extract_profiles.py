"""Extract measurements from four externally sourced film frames and PLOS figure 8.

Usage: python3 extract_profiles.py FRAME_DIRECTORY FIG8_PNG OUTPUT_NPZ
Expects frame-1920-198.16.jpg and similarly named 1920 x 1080 frame captures.
"""
from pathlib import Path
import sys
import cv2
import numpy as np

# In the rotated crop, each tuple is x left, x right, y left, y right.
# Rods in each frame run from rear to middle to front.
rows = {
    "198.16": [(182, 968, 74, 75), (215, 923, 92, 101), (127, 1002, 128, 135)],
    "198.24": [(188, 973, 72, 78), (217, 923, 92, 98), (126, 1007, 127, 136)],
    "199.24": [(166, 954, 39, 39), (199, 909, 56, 68), (104, 988, 94, 99)],
    "200.24": [(180, 976, 48, 57), (213, 929, 70, 83), (121, 1006, 105, 125)],
}
strips = [(46, 58), (84, 98), (99, 112)]


def channels(bgr):
    blue, green, red = bgr.astype(np.float32).T
    return np.stack([0.114 * blue + 0.587 * green + 0.299 * red, red - blue])


def rod_signals(frame_path, endpoints):
    frame = cv2.imread(str(frame_path))
    if frame is None or frame.shape[:2] != (1080, 1920):
        raise ValueError(f"Expected a 1920 x 1080 frame at {frame_path}")
    rotation = cv2.getRotationMatrix2D((960, 540), 10.5, 1)
    rotated = cv2.warpAffine(frame, rotation, (1920, 1080))
    crop = rotated[535:800, 695:1740]
    # Match the intermediate JPEG made when the endpoints were first measured.
    success, jpeg = cv2.imencode(".jpg", crop)
    if not success:
        raise ValueError("Crop encoding failed")
    crop = cv2.imdecode(jpeg, cv2.IMREAD_COLOR)
    rods = []
    for left, right, left_y, right_y in endpoints:
        x = np.linspace(left, right, 800, dtype=np.float32)[None, :]
        y = np.linspace(left_y, right_y, 800, dtype=np.float32)[None, :]
        samples = [cv2.remap(crop, x, y + dy, cv2.INTER_LINEAR)[0] for dy in range(-3, 4)]
        rods.append(channels(np.mean(samples, axis=0)))
    return rods


if __name__ == "__main__":
    directory, figure, destination = map(Path, sys.argv[1:])
    film = [rod_signals(directory / f"frame-1920-{t}.jpg", points) for t, points in rows.items()]
    specimen = cv2.resize(cv2.imread(str(figure)), (760, 229), interpolation=cv2.INTER_AREA)
    reference = [channels(np.median(specimen[lo:hi, 24:735], axis=0)) for lo, hi in strips]
    np.savez_compressed(destination, times=list(rows), strips=strips, film=film, reference=reference)
