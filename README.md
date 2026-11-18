# Reproducing data in "Perceived digital threats influencing smartphone use among the aging population" with a random number generator

## Summary

- All **38 of 38** values in the "Loading" column of **Table 8** ("Questionnaire items") are
  reproduced exactly, in table order, by NumPy's legacy generator with seed 42:
  `np.random.seed(42); np.round(np.random.uniform(8.5, 9.3, 38), 2)`.
- The paper presents them as factor loadings: "Table 8 displays item-wise loadings of factors for
  10 technological adoption structures." It does not say that any value was simulated.
- The text gives the range "(8.5–9.3)", which is the generator's range. Elsewhere it says the
  factor loadings ranged "from 0.737 to 0.983". A standardized loading cannot exceed 1.
- The supplementary dataset (785 respondents, 38 five-point items) reproduces Table 5 exactly, but
  its items are uncorrelated: Cronbach's alpha per construct is −0.083 to +0.077, against the
  0.872 to 0.971 the paper reports. No generator tested reproduces the dataset itself.

## Paper

Kanimozhi R., Padmavathi V., Ramesh P. S. "Perceived digital threats influencing smartphone use
among the aging population." *Scientific Reports* 2025; 15: 27813.
[doi:10.1038/s41598-025-12669-1](https://doi.org/10.1038/s41598-025-12669-1) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12310973).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

**Table 8**, captioned "Questionnaire items.", lists 38 items in 10 constructs, each with an
"Item Statement" and a "Loading" (`table8_loadings.csv`, transcribed from the article XML).

What the paper says about the column (Results and discussion, after Table 8):

> "Table 8 displays item-wise loadings of factors for 10 technological adoption structures.
> Adoption Ready (AR), EoUand Motivation to Use (MTU) each have substantial loading values
> (8.5–9.3), suggesting excellent internal coherence and dependable assessment."

and, under "Validation of the measurement tool", which describes a confirmatory factor analysis:
"the factor loadings for individual items were mostly strong, ranging from 0.737 to 0.983, which
reinforces the reliability of each construct being tested".

The study is a survey of older adults in Tamil Nadu: "The gathering of data performed from 5 Feb
2025 up to 20 Mar 2025." The data availability statement reads: "The datasets used during the current study
available from the corresponding author on reasonable request." The article also has one
supplementary file, "Supplementary Material 1" (`41598_2025_12669_MOESM1_ESM.xlsx`), a sheet of 785
respondents (see *Supporting observations*).

## Finding

```python
import numpy as np
np.random.seed(42)
loading = np.round(np.random.uniform(8.5, 9.3, 38), 2)   # Table 8, rows 1-38 in order
```

- **38 of 38 loadings reproduced** at the printed two decimals, every construct included.
- **Range and distribution.** Each value is a uniform draw between 8.5 and 9.3. The published
  values run from 8.52 to 9.28.
- **Stream positions.** The column takes draws 0–37 of the seeded stream, one per row, top to
  bottom. There is no gap and no other column.
- **Printing.** Row 1 is printed "8.8" while the other 37 have two decimals. The generator gives
  8.7996…, which rounds to 8.80; a program printing the rounded number without a fixed format
  shows it as 8.8. All 38 printed cells equal Python's `str()` of the rounded value.
- **No disclosure.** The paper does not say that the loadings, or any other values, were simulated
  or generated.

Run `python replay.py` (NumPy only); it writes `compare.csv` and exits non-zero on any mismatch.
It prints, last:

    38 of 38 Table 8 loadings reproduced at the printed 2 decimals.

`octave --no-gui --quiet replay.m` prints `38 of 38 Table 8 loadings reproduced in MATLAB/Octave.`

## Published vs generated values

First and last construct; `compare.csv` has all 38 rows, with the generator's exact output.

| Row | Construct | Item (abridged) | Loading, published | Loading, generated | Generator output |
|---|---|---|---|---|---|
| 1 | Adoption Ready (AR) | The people around me expect me … | 8.8 | 8.80 | 8.799632 |
| 2 | Adoption Ready (AR) | I am open to adopting new … | 9.26 | 9.26 | 9.260571 |
| 3 | Adoption Ready (AR) | I see a smartphone as an … | 9.09 | 9.09 | 9.085595 |
| 4 | Adoption Ready (AR) | I believe a smartphone will help … | 8.98 | 8.98 | 8.978927 |
| 35 | Motivation to Use (MTU) | I use technology because I find … | 9.27 | 9.27 | 9.272506 |
| 36 | Motivation to Use (MTU) | I feel encouraged to use digital … | 9.15 | 9.15 | 9.146718 |
| 37 | Motivation to Use (MTU) | I actively seek out digital solutions … | 8.74 | 8.74 | 8.743691 |
| 38 | Motivation to Use (MTU) | I feel more motivated to complete … | 8.58 | 8.58 | 8.578138 |

## Supporting observations (`python checks.py`)

`checks.py` downloads the supplementary workbook into `sources/` if it is missing.

1. **Table 8's values are outside the range of a factor loading.** All 38 exceed 1; a
   standardized loading lies between −1 and 1. The paper's own CFA paragraph gives 0.737 to 0.983.
2. **The supplementary file is the dataset behind Tables 4 and 5.**
   - Its six demographic columns give the Table 4 frequencies exactly: **20 of 20** categories,
     including both the "50–69" (368) and "60–69" (282) age groups that Table 4 lists.
   - Its 38 item columns give Table 5 exactly: **190 of 190** cells (|skewness|, |excess
     kurtosis|, mean, SD with ddof = 0, and the normal log-likelihood), using all 785 rows.
3. **The item responses behave like independent uniform choices.**
   - The five answers occur 5,996 / 5,932 / 6,016 / 5,912 / 5,974 times out of 29,830
     (chi-square 1.26 on 4 d.f. against equal shares).
   - Item means are 2.9121–3.0892 and SDs 1.3631–1.4606; a uniform choice among 1–5 has mean 3,
     SD 1.4142 and excess kurtosis −1.3. Table 5's "|Kurtosis|" values are 1.2088–1.3823.
   - The 703 inter-item correlations have mean −0.0009 and lie between −0.1017 and 0.1348.
4. **The dataset does not support the reliability the paper reports.** The paper says Cronbach's
   alpha was "between 0.872 and 0.971". In the dataset, alpha per construct is −0.083 to +0.077,
   and the mean within-construct correlation is −0.0266 to +0.0205.
5. **Sample sizes differ across the paper.**
   - The text says "we left with 714 useful responses used in further analysis".
   - Tables 4 and 5 and the dataset use 785.
   - The dataset has 582 smartphone users. Table 9 gives n = 543 users and 242 non-users, and the
     text below it gives n = 434 and n = 310.
   - 38 respondents are recorded as "Not aware" of smartphones and as using one.

## Not explained

- **The supplementary dataset's item responses.** They are not reproduced by any generator tested
  (see *Technical notes*). They could come from an untested generator, seed or layout, from a tool
  such as a spreadsheet's random functions, or from another process. The repository makes no claim
  about how they were produced.
- **Tables 6, 7, 9 and 11** (reliability coefficients, HTMT ratios, path coefficients, fit indices,
  VIFs) were screened and not matched by a generator, and they have not been recomputed from the
  dataset. Table 9's CFI (1.928, 1.935), SRMR and RMSEA values are above 1.
- **Why the loading range is printed in the text.** The sentence after Table 8 gives "(8.5–9.3)",
  the bounds of the uniform draw, rather than the observed 8.52–9.28.

## Open checks

- Fit the paper's CFA/SEM model to the supplementary dataset and compare with Tables 6, 7 and 9.
- Extend the stream search for the dataset's item responses to more seeds and generators,
  including R's own seeding and Excel.
- A web search found no earlier version (preprint, thesis or conference paper) by these authors.
  Table 3 is credited to "P. Pucer et al.", a survey by a different group (arXiv:2409.01771);
  how far Tables 9 and 10 follow that paper has not been compared.

## Technical notes

- `np.random.uniform(8.5, 9.3, n)` is `8.5 + (9.3 − 8.5) * random_sample(n)`, two 32-bit
  Mersenne Twister words per double. MATLAB's `rng(42); rand` gives the same doubles; GNU Octave
  seeds differently, so `replay.m` loads that state from `mt19937_seed42_state.txt`.
- **Dataset search.** `screen/` holds two searches of the 38 item columns (coded 1–5), both with
  no match:
  - `rngdetect screen --gpu --deep` on the columns, on the first 60 rows read across, and on the
    first 4,000 values read row by row (`rngdetect_screen_*.json`). This covers affine maps of
    uniform and normal streams, including `floor(a + b·u)`, for the generators and seeds in the
    `rngdetect` index.
  - `search_likert_streams.py`, an exhaustive search for integer draws 0–4, under any assignment of
    the five answers, from NumPy legacy, NumPy `default_rng`, NumPy `Generator(MT19937)` and Python
    `random`, for seeds 0–3999, 12345, 31415, 123456 and 1234567, with the bit-masking, top-bits,
    multiply-shift and double-based methods those libraries use (`search_seeds_*.log`). The only
    hits are chance runs of 18 values that do not continue over the rest of the row or column.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 8, column 'Loading' | `np.random.seed(42)`, then `8.5 + 0.8 * np.random.random_sample(38)` | `rng(42)`, then `8.5 + 0.8 * rand(38, 1)` | 0–37 | 38 of 38 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `table8_loadings.csv` | Table 8 transcribed from the article XML (S.No, Construct, Item Statement, Loading) |
| `table5_descriptives.csv` | Table 5 transcribed from the article XML (printed "− 1382.54" written as -1382.54) |
| `replay.py` | regenerates the 38 loadings with NumPy and compares every cell; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed42_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | checks that need no generator: Table 8's range, Tables 4 and 5 against the supplementary dataset, item correlations and alpha, sample sizes |
| `compare.csv` | row, construct, published loading, generator output before rounding, diff (published − generated) |
| `screen/` | the searches of the supplementary dataset's item responses, with their outputs |
| `sources/` | the supplementary workbook and the PMC record, for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors."
