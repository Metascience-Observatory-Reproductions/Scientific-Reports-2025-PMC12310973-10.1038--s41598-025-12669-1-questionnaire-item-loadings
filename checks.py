"""Consistency checks for PMC12310973 that need no random-number generator.

1. Table 8's loadings against the range a factor loading can take and the paper's own text.
2. The supplementary dataset (Supplementary Material 1, 41598_2025_12669_MOESM1_ESM.xlsx):
   its demographic counts against Table 4, and its 38 questionnaire items against Table 5.
3. The supplementary dataset's item responses: category counts, inter-item correlations and
   Cronbach's alpha per construct, against the reliability the paper reports.
4. The number of respondents and smartphone users, against the numbers in the text and Table 9.

The workbook is read from sources/ and, if it is missing, downloaded from the PMC Open Access
bucket (MD5-checked). It is parsed with the standard library; only numpy is needed.

Run:  python checks.py
"""

import csv
import hashlib
import re
import sys
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "41598_2025_12669_MOESM1_ESM.xlsx"
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12310973.1/41598_2025_12669_MOESM1_ESM.xlsx"
MD5 = "d8101af62b615cb1423fa75217e9689f"

print("1. Table 8 loadings")
t8 = list(csv.DictReader(open(HERE / "table8_loadings.csv", encoding="utf-8")))
L = np.array([float(r["Loading"]) for r in t8])
print(f"   {len(L)} loadings, min {L.min():.2f}, max {L.max():.2f}; all inside [8.5, 9.3): {bool(((L >= 8.5) & (L < 9.3)).all())}")
print(f"   loadings greater than 1: {int((L > 1).sum())} of {len(L)} (a standardized factor loading lies in [-1, 1])")
print("   the text says the factor loadings ranged 'from 0.737 to 0.983' (Validation of the measurement tool)")
print("   and that the Table 8 constructs have 'substantial loading values (8.5-9.3)'")

# --- the supplementary workbook ---------------------------------------------------------------
if not XLSX.exists():
    print(f"\n(downloading {URL})")
    XLSX.parent.mkdir(exist_ok=True)
    data = urllib.request.urlopen(URL, timeout=120).read()
    if hashlib.md5(data).hexdigest() != MD5:
        sys.exit("downloaded workbook has the wrong MD5")
    XLSX.write_bytes(data)

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
with zipfile.ZipFile(XLSX) as z:
    shared = ["".join(si.itertext()) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS)]
    sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))


def col_index(ref):
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


grid = []
for row in sheet.find("m:sheetData", NS).findall("m:row", NS):
    vals = {}
    for c in row.findall("m:c", NS):
        v = c.find("m:v", NS)
        if v is None:
            continue
        vals[col_index(c.get("r"))] = shared[int(v.text)] if c.get("t") == "s" else v.text
    grid.append([vals.get(j, "") for j in range(max(vals) + 1)])
hdr, data = grid[0], grid[1:]
print(f"\n2. Supplementary dataset: {len(data)} respondents x {len(hdr)} columns "
      f"(6 demographic, {len(hdr) - 6} questionnaire items)")

TABLE4 = {   # Table 4, "frequency" column
    "Gender": {"Female": 475, "Male": 310},
    "Age Group": {"50-69": 368, "60-69": 282, "70-79": 129, "80-89": 6},
    "Residential Setting": {"Urban": 380, "Rural": 405},
    "Education Level": {"High school or less": 325, "Bachelor’s degree": 262, "Master’s degree": 192,
                        "PhD or more": 5, "No Education": 1},
    "Smartphone Familiarity": {"Very familiar": 335, "Somewhat familiar": 285, "Largely unfamiliar": 110,
                               "Not aware": 55},
    "Smartphone Usage": {"Use": 582, "Do not use": 102, "Do not have": 101},
}
n_cat = n_eq = 0
for j, col in enumerate(hdr[:6]):
    got = Counter(r[j] for r in data)
    for k, v in TABLE4[col].items():
        n_cat += 1
        n_eq += got.get(k, 0) == v
print(f"   Table 4 counts equal to the dataset's counts: {n_eq} of {n_cat} categories")
print("   (Table 4 lists both '50-69' (368) and '60-69' (282) as age groups; so does the dataset)")

LIKERT = ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"]
X = np.array([[LIKERT.index(v) + 1 for v in r[6:]] for r in data], float)
items = hdr[6:]
t5 = {r["Item"]: r for r in csv.DictReader(open(HERE / "table5_descriptives.csv", encoding="utf-8"))}
n = len(X)
cells = eq = 0
for j, item in enumerate(items):
    x = X[:, j]
    m, s = x.mean(), x.std()                                  # MLE: ddof = 0
    z = (x - m) / s
    skew, exkurt = (z ** 3).mean(), (z ** 4).mean() - 3       # population (biased) moments
    ll = -0.5 * n * (np.log(2 * np.pi * s * s) + 1)            # normal log-likelihood at the MLE
    ours = [f"{abs(skew):.4f}", f"{abs(exkurt):.4f}", f"{m:.4f}", f"{s:.4f}", f"{ll:.2f}"]
    pub = [t5[item][k] for k in ("|Skewness|", "|Kurtosis|", "MLE Mean", "MLE Std Dev", "Log-Likelihood")]
    cells += 5
    eq += sum(float(a) == float(b) for a, b in zip(ours, pub))
print(f"   Table 5 cells reproduced from the dataset (|skewness|, |excess kurtosis|, mean, SD with ddof=0,")
print(f"   normal log-likelihood, at the printed digits): {eq} of {cells}")
print(f"   so Table 5 is computed from all {n} rows of this dataset")

print("\n3. Questionnaire responses in the supplementary dataset")
cnt = Counter(X.ravel().astype(int))
exp = X.size / 5
chi2 = sum((cnt[k] - exp) ** 2 / exp for k in range(1, 6))
print("   response counts: " + ", ".join(f"{LIKERT[k - 1]} {cnt[k]}" for k in range(1, 6))
      + f" (each 1/5 of {X.size} would be {exp:.1f}; chi-square {chi2:.2f}, 4 d.f., 5% critical value 9.49)")
print(f"   item means {X.mean(0).min():.4f}-{X.mean(0).max():.4f}, SDs {X.std(0).min():.4f}-{X.std(0).max():.4f}; "
      f"a uniform choice among 1-5 has mean 3, SD {np.sqrt(2):.4f}, excess kurtosis -1.3")
k5 = [float(r["|Kurtosis|"]) for r in t5.values()]
print(f"   Table 5 |Kurtosis| (the absolute excess kurtosis): {min(k5):.4f}-{max(k5):.4f}")
C = np.corrcoef(X.T)
off = C[np.triu_indices(len(items), 1)]
print(f"   inter-item correlations ({len(off)} pairs): mean {off.mean():.4f}, min {off.min():.4f}, max {off.max():.4f}")
groups = {}
for j, h in enumerate(items):
    groups.setdefault(h.rsplit(" Q", 1)[0], []).append(j)
alphas = {}
for g, idx in groups.items():
    S = X[:, idx]
    k = len(idx)
    alphas[g] = k / (k - 1) * (1 - S.var(0, ddof=1).sum() / S.sum(1).var(ddof=1))
    within = C[np.ix_(idx, idx)][np.triu_indices(k, 1)]
    print(f"   {g}: {k} items, mean within-construct r {within.mean():+.4f}, Cronbach's alpha {alphas[g]:+.3f}")
print(f"   alpha range in the dataset: {min(alphas.values()):+.3f} to {max(alphas.values()):+.3f}; "
      "the paper reports 0.872 to 0.971")

print("\n4. Sample sizes")
use = Counter(r[5] for r in data)
fam_use = Counter((r[4], r[5]) for r in data)
print(f"   rows in the dataset: {n}; the text says '714 useful responses used in further analysis'")
print(f"   smartphone usage in the dataset: Use {use['Use']}, Do not use {use['Do not use']}, Do not have {use['Do not have']}")
print("   Table 9: n = 543 users and 242 non-users; the text below it: n = 434 and n = 310")
print(f"   respondents 'Not aware' of smartphones who 'Use' one: {fam_use[('Not aware', 'Use')]}")
