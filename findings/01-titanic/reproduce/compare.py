"""Compare the LOC master scan and the Smithsonian 950-pixel preservation image.

Usage: python3 compare.py /path/to/17921u.tif /path/to/palmer950.jpg
Requires OpenCV and NumPy. Coordinates refer to the public 950 x 674 pixel scan.
"""
import sys

import cv2
import numpy as np

loc = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
si = cv2.imread(sys.argv[2], cv2.IMREAD_GRAYSCALE)
assert loc.shape == (2637, 4464) and si.shape == (674, 950)
cv2.setRNGSeed(1)
rough = np.array([[1.5, 0, 1115], [0, 1.5, 710], [0, 0, 1.0]])


def register(matrix):
    return cv2.warpAffine(loc, matrix[:2], (950, 674),
                          flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)


def local_contrast(image):
    smooth = cv2.GaussianBlur(image.astype(np.float32), (0, 0), 1.7)
    signal = smooth - cv2.GaussianBlur(smooth, (0, 0), 8)
    rms = np.sqrt(cv2.GaussianBlur(signal * signal, (0, 0), 8) + 0.5)
    return np.clip(signal / rms, -3, 3)


def fit_sky():
    source = local_contrast(si)
    target = local_contrast(register(rough))
    points = []
    matches = []
    radius = 25
    for y in (50, 100, 150):
        for x in range(45, 830, 88):
            template = source[y:y + 40, x:x + 70]
            search = target[y-radius:y+40+radius, x-radius:x+70+radius]
            scores = cv2.matchTemplate(search, template, cv2.TM_CCOEFF_NORMED)
            dy, dx = np.unravel_index(scores.argmax(), scores.shape)
            if scores.max() >= 0.27:
                points.append((x + 35, y + 20))
                matches.append((x + 35 + dx - radius, y + 20 + dy - radius))
    delta, inliers = cv2.estimateAffine2D(np.float32(points), np.float32(matches),
                                         ransacReprojThreshold=2, confidence=0.995)
    return rough @ np.vstack([delta, (0, 0, 1)]), len(points), int(inliers.sum())


def corr(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


matrix, matched, retained = fit_sky()
registered = register(matrix)
a, b = local_contrast(si), local_contrast(registered)
# Fixed locations and fixed displacement controls. No search in test windows.
print('Fitted sky windows:', matched, 'RANSAC inliers:', retained)
print('Smithsonian pixels to LOC master pixels:\n', matrix)
for label, rows in [('held-out sky', [210, 260]), ('foreground sea', [410, 470, 530])]:
    points = []
    controls = []
    for y in rows:
        for x in range(75, 800, 90):
            tile = a[y:y + 40, x:x + 70]
            points.append(corr(tile, b[y:y + 40, x:x + 70]))
            for dx in (-50, 50):
                controls.append(corr(tile, b[y:y + 40, x + dx:x + 70 + dx]))
    print(label, 'n', len(points), 'median r', round(float(np.median(points)), 3),
          'range', np.round([min(points), max(points)], 3),
          'shifted median', round(float(np.median(controls)), 3))

# The core/ice masks exclude the water and the sky above the mountain.
for label, x, y, w, h in [('left ice face', 710, 326, 39, 22),
                           ('dark cleft', 790, 332, 38, 22),
                           ('right ice face', 825, 328, 20, 22)]:
    print(label, 'r', round(corr(a[y:y+h, x:x+w], b[y:y+h, x:x+w]), 3))

# Optional third input is the native 2606 x 3801 raster of Everett's 1912 plate.
# Match automatically with no user-selected point, then count inliers located at sea.
if len(sys.argv) > 3:
    page = cv2.rotate(cv2.imread(sys.argv[3], cv2.IMREAD_GRAYSCALE), cv2.ROTATE_90_CLOCKWISE)
    page = cv2.resize(page, (950, 651), interpolation=cv2.INTER_AREA)
    detector = cv2.SIFT_create(nfeatures=4000, contrastThreshold=0.012)
    si_points, si_descriptors = detector.detectAndCompute(si, None)
    page_points, page_descriptors = detector.detectAndCompute(page, None)
    neighbors = cv2.BFMatcher().knnMatch(si_descriptors, page_descriptors, k=2)
    close = [m for m, n in neighbors if m.distance < 0.76 * n.distance]
    si_coords = np.float32([si_points[m.queryIdx].pt for m in close])
    page_coords = np.float32([page_points[m.trainIdx].pt for m in close])
    page_matrix, retained = cv2.estimateAffine2D(si_coords, page_coords, ransacReprojThreshold=3)
    inlier_y = si_coords[retained.ravel().astype(bool), 1]
    print('Everett feature matches:', len(close), 'affine inliers:', len(inlier_y),
          'below row 380:', int(np.count_nonzero(inlier_y >= 380)))
