"""Check the published tables and rerun calculations from a fresh checkout.

Run: python3 methodology/verify.py
Add --images to recompute Stonehenge scores; if Titanic inputs are present,
also verify their digests and rerun both Titanic comparisons.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
cases = root / "findings"


def run(script, *arguments):
    return subprocess.check_output([sys.executable, str(script), *map(str, arguments)], text=True)


def records(text):
    return list(csv.DictReader(io.StringIO(text)))


def require(condition, label):
    if not condition:
        raise SystemExit(f"FAIL: {label}")
    print(f"PASS: {label}")


def verify_images(titanic, stone):
    actual = records(run(stone / "reproduce/match_fragment.py"))
    expected = records((stone / "evidence/fragment-scores.csv").read_text())
    require(len(actual) == len(expected) and all(
        all(a[k] == b[k] for k in ["channel", "strip_start", "strip_stop", "seconds", "highest"])
        and all(abs(float(a[k]) - float(b[k])) < 0.0001 for k in ["rear", "middle", "front"])
        for a, b in zip(actual, expected)), "24 Stonehenge comparisons")
    reproduction = titanic / "reproduce"
    inputs = [reproduction / "inputs/17921u.tif", reproduction / "inputs/palmer950.jpg"]
    if not all(p.is_file() for p in inputs):
        print("Titanic scans optional: see findings/01-titanic/reproduce to download.")
        return
    for line in (reproduction / "inputs.sha256").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        require(hashlib.sha256((reproduction / name).read_bytes()).hexdigest() == digest,
                f"SHA-256 for {Path(name).name}")
    plate = titanic / "evidence/everett-1912.jpg"
    output = run(reproduction / "compare.py", *inputs, plate)
    marks = run(reproduction / "fine_marks.py", *inputs)
    require("RANSAC inliers: 23" in output and "affine inliers: 318 below row 380: 278" in output
            and "82/211" in marks and "55/708" in marks, "Titanic image results on reference inputs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", action="store_true")
    options = parser.parse_args()
    dagger = run(cases / "02-tutankhamun/reproduce/check_composition.py")
    require("+8.5% relative to blade, passes" in dagger and "-24.7% relative to blade, fails" in dagger,
            "dagger composition test")
    require("176 elapsed days" in run(cases / "03-dodo-voyage/reproduce/check_voyage.py"),
            "dodo ship landfall interval")
    require("381 years" in run(cases / "05-niagara-mummy/reproduce/check_ranges.py"),
            "published mummy date ranges")

    arch = cases / "06-archimedes"
    output = run(arch / "reproduce/count_lines.py")
    rows = records(output)
    statuses = Counter(r["status"] for r in rows)
    require(output == (arch / "evidence/line-inventory.csv").read_text() and len(rows) == 36
            and all(int(r["gap_elements"]) for r in rows)
            and statuses == {"no_greek_letters": 24, "supplied_only": 2, "contains_readings": 10},
            "36 Archimedes lines and their text categories")

    archers = run(cases / "atlantis-archers/reproduce/check_archers.py").lower()
    require("passages with 'archers': 4 of 4" in archers and "online jowett 18" in archers
            and "difference 120000" in archers and "online jowett copies with 'archers': 0 of 5" in archers,
            "Atlantis archers omitted from five online copies")

    titanic, stone = cases / "01-titanic", cases / "07-stonehenge"
    marks = records((titanic / "evidence/mark-comparisons.csv").read_text())
    eligible = Counter(r["region"] for r in marks)
    aligned = Counter(r["region"] for r in marks if r["aligned_match"] == "1")
    require(eligible == {"sky": 211, "sea": 708} and aligned == {"sky": 82, "sea": 55},
            "Titanic mark inventory")
    scores = records((stone / "evidence/fragment-scores.csv").read_text())
    winners = Counter((r["channel"], r["highest"]) for r in scores)
    require(winners == {("brightness", "front"): 10, ("brightness", "middle"): 2,
                        ("red_minus_blue", "rear"): 6, ("red_minus_blue", "middle"): 3,
                        ("red_minus_blue", "front"): 3}, "Stonehenge rankings by colour measure")
    clock = run(cases / "snooze-button/reproduce/check_chronology.py")
    require("49 years and 10 days" in clock and "69 rows, 61 indexed descriptions" in clock
            and "58 records" in clock, "snooze patent chronology and screening counts")
    if options.images:
        verify_images(titanic, stone)


if __name__ == "__main__":
    main()
