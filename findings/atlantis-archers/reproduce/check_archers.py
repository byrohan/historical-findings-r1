"""Count the archers in Critias 119a-b across the Greek, printed Jowett and online Jowett.

Reads only the files in ../evidence. Standard library only. Python 3.
"""
import csv
import unicodedata
from pathlib import Path

evidence = Path(__file__).resolve().parents[1] / "evidence"


def nfc(text):
    return unicodedata.normalize("NFC", text)


# 1. The Greek.
greek = {}
for line in (evidence / "greek-critias.txt").read_text(encoding="utf8").splitlines():
    if line and not line.startswith("#"):
        label, section, text = line.split("\t")
        greek[label] = nfc(text)
levy = greek["levy"]
print("Greek 119a-b contains τοξότας (archers):", nfc("τοξότας") in levy)

# 2. The English witnesses, grouped by kind.
with (evidence / "witnesses.csv").open(encoding="utf8") as stream:
    witnesses = list(csv.DictReader(stream))
printed = [r for r in witnesses if r["kind"] == "print"]
gutenberg = [r for r in witnesses if r["witness"].startswith("gutenberg")]
online = [r for r in witnesses if r["kind"] == "online" and not r["witness"].startswith("gutenberg")]


def with_archers(rows):
    return sum("archers" in r["passage_as_printed"] for r in rows)


print(f"Printed Jowett (1875, 1892) passages with 'archers': {with_archers(printed)} of {len(printed)}")
print(f"Project Gutenberg Jowett passages with 'archers': {with_archers(gutenberg)} of {len(gutenberg)}")
print(f"Other online Jowett copies with 'archers': {with_archers(online)} of {len(online)}")

# 3. The headcount per lot.
lots = 6 * 10_000 if "μυριάδες δὲ συμπάντων τῶν κλήρων ἦσαν ἕξ" in greek["lots"] else None
mit = next(r["passage_as_printed"] for r in witnesses if r["witness"] == "mit")
per_lot_greek = per_lot_online = 0
with (evidence / "headcount.csv").open(encoding="utf8") as stream:
    for row in csv.DictReader(stream):
        n = int(row["per_lot"])
        in_greek = nfc(row["greek_form"]) in levy
        in_online = (not row["english_term"]) or row["english_term"] in mit
        per_lot_greek += n * in_greek
        per_lot_online += n * in_online
        if in_greek != in_online:
            print(f"  in the Greek but not the online English: {row['category']} ({n} per lot)")
print(f"Men listed per lot, excluding the leader and the chariot crew: Greek {per_lot_greek}, online Jowett {per_lot_online}")
print(f"Lots: {lots}")
total_greek, total_online = per_lot_greek * lots, per_lot_online * lots
print(f"Men over all lots: Greek {total_greek}, online Jowett {total_online}, difference {total_greek - total_online}")

# 4. Do Plato's own numbers hold together? (They make 60,000 lots a sound multiplier.)
plain_area = 3000 * 2000
lot_area = 10 * 10
print(f"Plain {plain_area} square stadia = {lots} lots x {lot_area}: {plain_area == lots * lot_area}")
perimeter = 2 * (3000 + 2000)
print(f"Ditch length 10000 stadia = plain perimeter {perimeter}: {perimeter == 10000}")
ships = 1200
sailors = 4 * lots
print(f"Sailors {sailors} / {ships} ships = {sailors / ships:.0f} per ship")
assert all(nfc(w) in greek[k] for k, w in [("plain", "τρισχιλίων"), ("plain", "δισχιλίων"), ("ditch", "μυρίων"), ("levy", "διακοσίων καὶ χιλίων νεῶν")])
