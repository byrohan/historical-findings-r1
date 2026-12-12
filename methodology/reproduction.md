# Reproducing the checks

Run the following commands from the repository root. To check all seven published results in one pass, run `python3 methodology/verify.py`. It uses the standard library. Add `--images` after installing NumPy and OpenCV to recalculate the Stonehenge scores. If the two Titanic scans are in place, the same option runs both original image tests as well. The archival sources and narratives can also be read directly on GitHub.

| Case | Inputs and check |
| --- | --- |
| [Titanic](../findings/01-titanic/reproduce/) | Retrieve the two institutional scans, use the bundled 1912 plate and run the two comparisons. Compare the output with the recorded results. |
| [Dagger](../findings/02-tutankhamun/reproduce/) | `python3 findings/02-tutankhamun/reproduce/check_composition.py` reads both elements and prints percent differences and tolerances. |
| [Dodo](../findings/03-dodo-voyage/evidence/voyage-chronology.csv) | Compare the dates with the linked printed pages and company minutes. `python3 findings/03-dodo-voyage/reproduce/check_voyage.py` gives elapsed days from departure to landfall. |
| [Niagara](../findings/05-niagara-mummy/evidence/reported-dates.csv) | `python3 findings/05-niagara-mummy/reproduce/check_ranges.py` compares the calendar-age intervals as reported. |
| [Archimedes](../findings/06-archimedes/reproduce/) | `python3 findings/06-archimedes/reproduce/count_lines.py` reads the bundled edition and emits one row per line. |
| [Stonehenge](../findings/07-stonehenge/reproduce/) | Run the fragment match from the bundled numerical profiles, then inspect the archive caption search and film timestamps. |
| [Atlantis archers](../findings/atlantis-archers/) | `python3 findings/atlantis-archers/reproduce/check_archers.py` compares the Greek, printed Jowett and online Jowett passages in the bundled files and recomputes the headcount. |
| [Snooze button](../findings/snooze-button/) | `python3 findings/snooze-button/reproduce/check_chronology.py` checks the interval and screening counts. The facsimiles folder also includes SHA-256 checksums. |

The five text and arithmetic checks use Python 3's standard library. The photographic comparisons also use NumPy and OpenCV. Their environments, file identifiers and expected outputs are recorded in the two reproduction folders. Results from different image-processing builds can differ slightly.

To cite an analysis, use its case number, the particular evidence file and a GitHub commit permalink, alongside the institution’s object identifier or publication DOI.
