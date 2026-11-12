"""Regenerate the "Loading" column of Table 8 of PMC12310973 from np.random.seed(42).

Paper: Kanimozhi R., Padmavathi V., Ramesh P. S. "Perceived digital threats influencing smartphone
use among the aging population", Scientific Reports 15, 27813 (2025).
https://doi.org/10.1038/s41598-025-12669-1

Table 8 ("Questionnaire items") lists 38 questionnaire items in 10 constructs, each with a
"Loading" (transcribed in table8_loadings.csv). This script regenerates all 38 loadings, in table
order, as

    np.random.seed(42)
    loading = np.round(np.random.uniform(8.5, 9.3, 38), 2)

and compares every cell with the published value. It writes compare.csv (published, generated =
the generator's exact output before rounding, diff = published - generated) and exits non-zero
unless every published loading equals the generated value rounded to 2 decimals.

Run:  python replay.py      (needs only numpy)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# --- the generating recipe ---------------------------------------------------------------
np.random.seed(42)
raw = np.random.uniform(8.5, 9.3, 38)          # stream positions 0-37, one per table row
gen = np.round(raw, 2)

# --- compare with the published table ------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table8_loadings.csv", encoding="utf-8")))
assert len(rows) == len(raw) == 38

out, n_ok, n_text = [], 0, 0
for r, g_raw, g in zip(rows, raw, gen):
    pub = float(r["Loading"])
    ok = pub == float(g)                        # equal at the printed 2 decimals
    n_ok += ok
    n_text += r["Loading"] == str(float(g))     # printed text = Python's str() of the rounded value
    d = pub - float(g_raw)
    out.append({"row": r["row"], "S.No": r["S.No"], "Construct": r["Construct"],
                "published": r["Loading"], "generated": repr(float(g_raw)),
                "diff": "0" if d == 0 else f"{d:.2e}"})

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

constructs = {}
for o, g in zip(out, gen):
    k = constructs.setdefault(o["Construct"], [0, 0])
    k[0] += float(o["published"]) == float(g)
    k[1] += 1
for c, (ok, n) in constructs.items():
    print(f"{c}: {ok} of {n}")
print(f"printed text identical to str(round(value, 2)): {n_text} of {len(out)}")
print(f"\n{n_ok} of {len(out)} Table 8 loadings reproduced at the printed 2 decimals.")
sys.exit(0 if n_ok == len(out) else 1)
