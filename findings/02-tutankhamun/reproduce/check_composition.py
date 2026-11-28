"""Apply the published relative tolerance to the reported central values."""
import csv
from decimal import Decimal
from pathlib import Path

source = Path(__file__).resolve().parents[1] / "evidence" / "composition.csv"
with source.open() as rows:
    for row in csv.DictReader(rows):
        blade = Decimal(row["blade_wt_percent"])
        meteorite = Decimal(row["kharga_mg_per_g"]) / 10
        tolerance = Decimal(row["tolerance_percent"]) / 100
        low, high = blade * (1 - tolerance), blade * (1 + tolerance)
        difference = 100 * (meteorite - blade) / blade
        result = "passes" if low <= meteorite <= high else "fails"
        print(f'{row["element"]}: {meteorite} wt% against [{low}, {high}], '
              f'{difference:+.1f}% relative to blade, {result}')
