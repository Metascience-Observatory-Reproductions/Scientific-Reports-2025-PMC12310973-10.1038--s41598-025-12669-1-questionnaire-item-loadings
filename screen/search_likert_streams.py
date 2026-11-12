"""Search common generators for the questionnaire responses of the supplementary dataset.

The 38 item columns of 41598_2025_12669_MOESM1_ESM.xlsx hold one of five answers each. This script
asks whether any of them is a run of integer draws 0-4 (in any assignment of the five answers to
the five integers) from these generators and seeds:

  np   NumPy legacy RandomState(seed)  (np.random.seed; the same words as MATLAB rng(seed))
  py   Python random.Random(seed)
  pcg  NumPy default_rng(seed)  (PCG64)
  mtg  NumPy Generator(MT19937(seed))

with these ways of turning the generator's 32-bit words into an integer 0-4:

  mask_lo3  word & 7, rejecting 5-7            (NumPy legacy randint(0, 5), choice of 5 options)
  top3      word >> 29, rejecting 5-7          (Python random.choice / randint / randrange)
  r36       (word >> 16) & 7, rejecting 5-7    (R >= 3.6 sample(); only meaningful with R's words)
  floor5    floor(5 * word / 2**32)            (NumPy Generator integers; old R sample())
  dbl0/dbl1 floor(5 * u), u a 53-bit double from two words, either alignment
            (choice with p = [0.2] * 5, Python random.choices, MATLAB ceil(5 * rand))

Rejection sampling discards words without changing the order of the accepted values, so every
call of these kinds is a contiguous run of the filtered sequence. The queries are the first 18
values of the first two rows, the first two columns, the last row and the last column; a hit
needs all 18 to match, and is then checked over the whole row or column. The first 150,000 words
of each seed are searched.

Run:  python screen/search_likert_streams.py LO HI [extra seeds ...]   (seeds LO..HI-1)
"""

import itertools
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np

XLSX = Path(__file__).resolve().parents[1] / "sources" / "41598_2025_12669_MOESM1_ESM.xlsx"   # python checks.py fetches it
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
with zipfile.ZipFile(XLSX) as z:
    shared = ["".join(si.itertext()) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS)]
    sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
grid = []
for row in sheet.find("m:sheetData", NS).findall("m:row", NS):
    vals = {}
    for c in row.findall("m:c", NS):
        v = c.find("m:v", NS)
        if v is not None:
            col = 0
            for ch in re.match(r"[A-Z]+", c.get("r")).group(0):
                col = col * 26 + ord(ch) - 64
            vals[col - 1] = shared[int(v.text)] if c.get("t") == "s" else v.text
    grid.append([vals.get(j, "") for j in range(max(vals) + 1)])
LIKERT = ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"]
X = np.array([[LIKERT.index(v) for v in r[6:]] for r in grid[1:]], np.int64)

L = 18
PW = 5 ** np.arange(L, dtype=np.int64)
SEQS = {"row0": X[0], "row1": X[1], "col0": X[:, 0], "col1": X[:, 1], "lastrow": X[-1], "lastcol": X[:, -1]}
queries = {}
for name, seq in SEQS.items():
    for p in itertools.permutations(range(5)):
        queries[int((np.array(p)[seq[:L]] * PW).sum())] = (name, p)
QKEYS = np.array(sorted(queries), np.int64)
NW = 150000


def check(tag, seed, v):
    n = len(v) - L
    h = np.zeros(n, np.int64)
    for k in range(L):
        h += v[k:k + n] * PW[k]
    for i in np.nonzero(np.isin(h, QKEYS))[0]:
        name, p = queries[int(h[i])]
        full = np.array(p)[SEQS[name]]
        m = min(len(full), len(v) - i)
        print(f"HIT {tag} seed {seed} position {i} {name} perm {p}: "
              f"{int((v[i:i + m] == full[:m]).sum())} of {m} values match", flush=True)


def np_words(s):
    return np.random.RandomState(s).randint(0, 2**32, size=NW, dtype=np.uint64).astype(np.int64)


def py_words(s):
    return np.frombuffer(random.Random(s).getrandbits(32 * NW).to_bytes(4 * NW, "little"), "<u4").astype(np.int64)


def pcg_words(s):
    r = np.random.default_rng(s).bit_generator.random_raw(NW // 2).astype(np.uint64)
    w = np.empty(2 * len(r), np.int64)
    w[0::2] = (r & np.uint64(0xFFFFFFFF)).astype(np.int64)
    w[1::2] = (r >> np.uint64(32)).astype(np.int64)
    return w


def mtg_words(s):
    return np.random.Generator(np.random.MT19937(s)).bit_generator.random_raw(NW).astype(np.int64)


def transforms(w):
    out = {}
    a = w & 7
    out["mask_lo3"] = a[a < 5]
    a = w >> 29
    out["top3"] = a[a < 5]
    a = (w >> 16) & 7
    out["r36"] = a[a < 5]
    out["floor5"] = (w * 5) >> 32
    for al in (0, 1):
        a = w[al::2][: (len(w) - al) // 2]
        b = w[al + 1::2][: len(a)]
        out[f"dbl{al}"] = np.floor(5 * (((a >> 5) * 67108864 + (b >> 6)) / 9007199254740992.0)).astype(np.int64)
    return out


lo, hi = int(sys.argv[1]), int(sys.argv[2])
extra = [int(x) for x in sys.argv[3:]]
for s in list(range(lo, hi)) + extra:
    for fam, fn in (("np", np_words), ("py", py_words), ("pcg", pcg_words), ("mtg", mtg_words)):
        for t, v in transforms(fn(s)).items():
            check(f"{fam}:{t}", s, v)
print(f"searched seeds {lo}-{hi - 1}" + (f" and {' '.join(map(str, extra))}" if extra else ""))
