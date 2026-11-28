"""Elapsed days between two dated entries in the voyage calendar."""
import csv
from datetime import date
from pathlib import Path

source = Path(__file__).resolve().parents[1] / "evidence" / "voyage-chronology.csv"
with source.open() as stream:
    events = {row["event"]: date.fromisoformat(row["date"]) for row in csv.DictReader(stream)}
start, finish = events["depart_mauritius"], events["english_landfall"]
print(f"{start} to {finish}: {(finish - start).days} elapsed days")
