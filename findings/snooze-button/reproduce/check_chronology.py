"""Compare dated events and count the rows of the original screening logs."""
from collections import Counter
import csv
from datetime import date
from pathlib import Path

evidence = Path(__file__).resolve().parents[1] / "evidence"
with (evidence / "chronology.csv").open() as stream:
    dates = {row["event"]: date.fromisoformat(row["date"]) for row in csv.DictReader(stream)}
grant, retail = dates["trautman_grant"], dates["ge_retail_ad"]
years = retail.year - grant.year - ((retail.month, retail.day) < (grant.month, grant.day))
anniversary = grant.replace(year=grant.year + years)
print(f"Patent grant to dated GE advertisement: {years} years and {(retail-anniversary).days} days")
with (evidence / "patent-screen.tsv").open() as stream:
    records = list(csv.DictReader(stream, delimiter="\t"))
classes = Counter(r["classification searched"] for r in records)
indexed = sum(r["indexed description retrieved"] == "True" for r in records)
print(f"Patent screen: {len(records)} rows, {indexed} indexed descriptions")
print("Rows per class:", dict(sorted(classes.items())))
with (evidence / "archive-literature-screen.tsv").open() as stream:
    print("Literature screen:", len(list(csv.DictReader(stream, delimiter="\t"))), "records")
