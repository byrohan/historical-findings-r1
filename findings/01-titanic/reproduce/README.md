# Reproduce the iceberg comparisons

The code takes the Library of Congress master TIFF (4,464 × 2,637), the Smithsonian 950-pixel derivative (950 × 674) and a scan of the Everett plate (2,606 × 3,801 before rotation). The plate is included in the evidence folder. These particular derivatives matter because the test regions use fixed pixel coordinates. [LOC master](https://tile.loc.gov/storage-services/master/pnp/ds/17900/17921u.tif) · [Smithsonian image](https://ids.si.edu/ids/deliveryService?id=NMAH-AHB2012q12160&max=950) · [Everett page image](https://archive.org/download/wrecksinkingofti00ever/page/n207/mode/1up)

From this directory, using Python 3 and a virtual environment if desired:

```sh
python3 -m pip install numpy opencv-python-headless
mkdir -p inputs
curl --fail --location 'https://tile.loc.gov/storage-services/master/pnp/ds/17900/17921u.tif' -o inputs/17921u.tif
curl --fail --location 'https://ids.si.edu/ids/deliveryService?id=NMAH-AHB2012q12160&max=950' -o inputs/palmer950.jpg
shasum -a 256 -c inputs.sha256
python3 compare.py inputs/17921u.tif inputs/palmer950.jpg ../evidence/everett-1912.jpg
python3 fine_marks.py inputs/17921u.tif inputs/palmer950.jpg
```

[Recorded output](../evidence/image-test-output.txt) was produced using OpenCV 5.0.0 and NumPy 2.5.4. compare.py estimates an affine transform from the upper sky, applies it to lower regions, and independently matches the book plate to the close print. fine_marks.py fixes the original transform and compares small, separated dark marks against displacement controls. Image-processing library versions can affect the last digits and feature counts. The comparison figure crops, aligns and contrast-stretches two historical prints for visual inspection. The numerical tests use the original downloaded scans.

For the row-level results, run `python3 export_measurements.py inputs/17921u.tif inputs/palmer950.jpg rebuilt-data`. Compare the three output CSV files with the versions in the evidence folder. [Measurement inventory](../evidence/06-audit-data.md)
