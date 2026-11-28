"""Count photographic register entries and print the six stone-sampling records."""
import csv
from pathlib import Path
import sys

with Path(sys.argv[1]).open(encoding="latin-1", newline="") as source:
    # Each physical line is a database record; double quotes can be caption text.
    rows = list(csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE))
year = [row for row in rows if row["TAKEN"].split(" ")[0].endswith("/1958")]
january = sum(row["TAKEN"].startswith("1/1/1958 ") for row in year)
print(f"{len(rows)} entries, {len(year)} dated 1958, {january} dated 1 January 1958")
for row in rows:
    if row["NEG_NO"] in {f"{i}.00" for i in range(51883, 51889)}:
        print(row["NEG_NO"].split(".")[0], row["CAPTION"])
