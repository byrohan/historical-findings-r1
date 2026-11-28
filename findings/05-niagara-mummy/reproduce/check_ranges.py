"""Distance between the closest published calendar endpoints, in BCE."""
import csv
from pathlib import Path

source = Path(__file__).resolve().parents[1] / "evidence" / "reported-dates.csv"
with source.open() as stream:
    older, younger = sorted(csv.DictReader(stream), key=lambda r: -int(r["oldest_bce"]))
earlier_endpoint, later_endpoint = int(older["youngest_bce"]), int(younger["oldest_bce"])
gap = max(0, earlier_endpoint - later_endpoint)
print(f"Closest reported endpoints: {earlier_endpoint} and {later_endpoint} BCE. Gap: {gap} years.")
