"""Test for shared fine image texture after the sky registration in compare.py.

Run with Python, NumPy and OpenCV. Supply the LOC TIFF and the Smithsonian JPEG
in that order. The exact inputs are publicly downloadable.

LOC TIFF, original scan
https://tile.loc.gov/storage-services/master/pnp/ds/17900/17921u.tif
SHA256 2c305fccd8331e01d6ea0cab09defaff11be751e43fe8a9e2e782e6f74af23aa

Smithsonian, public 950-pixel derivative used for pixel coordinates
https://ids.si.edu/ids/deliveryService?id=NMAH-AHB2012q12160&max=950
SHA256 0a9416010b9c9526046fc345f0495c5e2a8d5ffac62aae1f24f03d8fc37a91e8
For visual inspection at 2300 pixels, replace max=950 with max=2300.

The matrix is the result of compare.py on these inputs. Holding it fixed avoids
using any test-region marks to refine the alignment. Its templates use rows
50 to 189. Their training searches extend as far as row 214. The comparison
below starts at 285, leaving space for all Gaussian-filter kernels, including
both 8-pixel-sigma filters used for contrast in the fitted training windows.
The sky sample ends above both ice formations. Shift controls estimate local
chance coincidence for this fixed transform. They do not test global priority,
camera ownership, or the mechanism that produced the relationship.
"""
import sys

import cv2
import numpy as np


def dark_marks(image, row_start, row_stop, col_stop):
    image = image.astype(np.float32)
    fine = cv2.GaussianBlur(image, (0, 0), 0.8)
    broad = cv2.GaussianBlur(image, (0, 0), 2.7)
    signal = fine - broad
    mask = np.zeros(signal.shape, dtype=bool)
    mask[row_start:row_stop, 65:col_stop] = True
    threshold = np.percentile(signal[mask], 3)
    five_pixel_min = cv2.erode(signal, np.ones((5, 5), np.uint8))
    return mask & (signal <= threshold) & (signal == five_pixel_min)


def check_region(label, row_start, row_stop, col_stop):
    marks = dark_marks(smithsonian, row_start, row_stop, col_stop)
    other = dark_marks(registered, row_start, row_stop, col_stop)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    nearby = cv2.dilate(other.astype(np.uint8), kernel).astype(bool)
    y, x = np.where(marks)
    inside = (x > 94) & (x < col_stop - 35)
    x, y = x[inside], y[inside]
    shifts = list(range(-28, -7)) + list(range(8, 29))
    rates = [np.mean(nearby[y, x + dx]) for dx in shifts]
    count = np.count_nonzero(nearby[y, x])
    print(f'{label}: {count}/{len(y)} = {count / len(y):.1%}; '
          f'shift controls median {np.median(rates):.1%}, max {max(rates):.1%}')


if __name__ == '__main__':
    loc = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
    smithsonian = cv2.imread(sys.argv[2], cv2.IMREAD_GRAYSCALE)
    assert loc.shape == (2637, 4464) and smithsonian.shape == (674, 950)
    matrix = np.array([[1.48536090, 0.02, 1115.42077],
                       [-0.031622719, 1.49833333, 722.249467]])
    registered = cv2.warpAffine(loc, matrix, (950, 674),
                                flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    check_region('Sky rows 285–322, x below 630', 285, 323, 630)
    check_region('Foreground sea rows 405–599', 405, 600, 865)
