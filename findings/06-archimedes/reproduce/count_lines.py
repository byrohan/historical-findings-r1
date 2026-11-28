"""Export the TEI line inventory for 170 verso as CSV on standard output."""
import csv
import sys
import unicodedata
from pathlib import Path
import xml.etree.ElementTree as ET

edition = Path(__file__).resolve().parents[1] / "evidence" / "170v-163r_Arch21v_TEI_Netz-Wilson.xml"
ns = "{http://www.tei-c.org/ns/1.0}"


def greek(text):
    return "".join(ch for ch in text or ""
                   if ch.isalpha() and "GREEK" in unicodedata.name(ch, ""))


def collect(node, row, supplied=False):
    """Visit mixed content, keeping a child's tail in its parent's scope."""
    if node.tag == ns + "note":
        return
    supplied = supplied or node.tag == ns + "supplied"
    row["gap_elements"] += int(node.tag == ns + "gap")
    key = "supplied_letters" if supplied else "other_letters"
    row[key] += greek(node.text)
    for child in node:
        collect(child, row, supplied)
        row[key] += greek(child.tail)


def lines():
    for block in ET.parse(edition).iter(ns + "ab"):
        column = None
        row = None
        for element in block:
            if element.tag == ns + "milestone" and element.get("unit") == "folio":
                column = element.get("n")
                row = None
            elif element.tag == ns + "lb" and column in {"170v1", "170v2"}:
                row = dict(column=column, line=element.get("n"), gap_elements=0,
                           supplied_letters="", other_letters=greek(element.tail))
                yield row
            elif row is not None:
                collect(element, row)
                row["other_letters"] += greek(element.tail)


rows = list(lines())
for row in rows:
    if row["other_letters"]:
        row["status"] = "contains_readings"
    elif row["supplied_letters"]:
        row["status"] = "supplied_only"
    else:
        row["status"] = "no_greek_letters"
writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
writer.writeheader()
writer.writerows(rows)
