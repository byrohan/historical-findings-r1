# Reproduce the fragment and archive comparisons

The score calculation runs offline from this directory with Python 3, NumPy and OpenCV. The recorded results used OpenCV 5.0.0 and NumPy 2.5.4.

```sh
python3 -m pip install numpy opencv-python-headless
python3 match_fragment.py > fragment-check.csv
diff ../evidence/fragment-scores.csv fragment-check.csv
```

[profiles.npz](../evidence/profiles.npz) contains measured one-dimensional signals. The film array has dimensions 4 frames × 3 rods × 2 colour measures × 800 samples. The reference array has dimensions 3 strips × 2 measures × 711 samples. Rows are rear, middle, front. The measures are weighted brightness and red minus blue. Every CSV score is the largest correlation found over the permitted positions, orientations and scales. Searching many placements can produce a high score by chance. The ranking's sensitivity to the colour measure matters more here than any single maximum.

To re-extract the measurements, use archive reel 16437 around 198–200 seconds. The four timestamps are printed in the CSV. The original captures were 1920 × 1080 JPEGs. Streaming transcodes and capture methods can shift pixels. Name the frames as shown in the extraction script and supply the PNG of the laboratory photograph. The script records the exact rotation, crop and 12 hand-selected rod centre lines. Read the numerical results alongside the accessible film and the specimen photograph. [Film at the relevant moment](https://player.vimeo.com/video/786589297#t=198s) · [Nash et al., figure 8](https://doi.org/10.1371/journal.pone.0254760.g008)

```sh
python3 extract_profiles.py frame-directory fig8.png rebuilt-profiles.npz
```

For the archive search, download the Atkinson photographic register as ATKPHOTO.txt. Compare the counts and six selected records with the saved output. The numeric identifier corresponds to a Historic England record prefixed with P. [Original register](https://archaeologydataservice.ac.uk/catalogue/adsdata/arch-434-1/dissemination/txt/ATKPHOTO.txt)

```sh
python3 audit_catalogue.py ATKPHOTO.txt
```

[Archive counts and catalogue entries](../evidence/atkinson-register.txt) · [Discussion of the photographs](../evidence/05-photo-register.md)
