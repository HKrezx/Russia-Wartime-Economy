# Replication guide

[Collection](../README.md) · [По-русски](ru.md) · [First study](../from-battlefield-to-economy/README.md) · [Better Russia](../better-russia/README.md)

## 1. Start with a clean copy

Clone the private repository with an account that has access, or use **Code → Download ZIP** and extract it. Open the directory containing both study folders and `verify.py`. Use Python 3.11 or later. Start **every command in this collection** here, including commands in individual study guides. On Windows, replace `python3` in any example with `py -3` or `python` as appropriate.

| Platform | Command |
| --- | --- |
| macOS or Linux | `python3 -I -S -B verify.py` |
| Windows with the Python launcher | `py -3 -I -S -B verify.py` |
| Windows with Python on PATH | `python -I -S -B verify.py` |

The verifier reads the two inventories, checks stored file hashes and local Markdown links, runs the checks below and verifies the inventories again. It uses only Python’s standard library. The [automated workflow](../.github/workflows/replication.yml) runs the same checks on Windows and Ubuntu with explicit `--strict --tables` flags. A successful run ends with **PASS | Both studies verified within their documented scope.**

### Read the replication summary

The final block is printed only if both checks pass. Use `python3 -I -S -B verify.py --tables` to see both study logs and the 38 regression rows in the first paper. All tables are checked in either mode. The shared verifier always enforces a clean checkout.

- **From Battlefield to Economy.** Each [B01](models.md#read-one-estimate) line compares the full estimate (`beta`) with the estimate omitting the April–May 2022 pair (`drop_first`). The display rounds [reference values](../from-battlefield-to-economy/baseline/reference.json#L3-L61) after the [new fits match every field](../from-battlefield-to-economy/baseline/reproduce.py#L159-L170). A sign change indicates sensitivity to one observation. The pair stays in both main fits.
- **Better Russia.** The range across four price forecasts and the two Huber GDP comparisons use [Table 6](../better-russia/paper/README.md#table-6) ratios, with 2021 set to 100. The range describes differences between methods. It is not a confidence interval. [Re-estimation](#3-refit-better-russia-with-local-inputs) is separate.

## 2. Trace a result

### From Battlefield to Economy

Start at [Table 1, row 1](../from-battlefield-to-economy/paper/tables.csv). Look up Russia, B01, term 2 in the [estimate register](../from-battlefield-to-economy/results/estimates.csv). The [baseline program](../from-battlefield-to-economy/baseline/reproduce.py) also runs the single-pair deletions used to diagnose sensitivity.

```sh
python3 -I -S -B from-battlefield-to-economy/verify.py --strict --tables
python3 -I -S -B from-battlefield-to-economy/baseline/reproduce.py --json
```

- **Statistical register.** The offline route refits 152 of 212 contrasts. See [availability](../from-battlefield-to-economy/results/availability.csv) for the remaining 60 and [additional inputs](../from-battlefield-to-economy/ACCESS.csv) for their calendars.
- **Manuscript.** Of 54 rows compared between Word and LaTeX, 18 are checked against fresh fits, 20 against saved estimates and 16 across formats only. The [table guide](../from-battlefield-to-economy/paper/README.md) distinguishes repeated terms from distinct estimates.
- **Archive.** The [full procedure](../from-battlefield-to-economy/research/README.md) needs the original files. The ordinary check reads the saved comparison summary. It does not rerun the archived comparisons.

### Better Russia

In [Table 6](../better-russia/paper/README.md#table-6), compare the first and fourth GDP rows. The [stored ratios](../better-russia/results/statistics.json#L522-L554) are under `starts`. The [table program](../better-russia/code/tables.py#L58-L60) subtracts one from each ratio and multiplies by 100. The verifier compares the resulting rows with the exact LaTeX source.

```sh
python3 -I -S -B better-russia/verify.py
```

This checks all 32 rows of the seven tables. It does not re-estimate the models, redraw the article figures or compile a PDF. Directly stored inputs provide a check on transcription only.

## 3. Refit Better Russia with local inputs

This step is optional. It requires permission to use the [17 exact files](../better-russia/inputs.csv) and a local installation of base R with `Rscript` on your PATH. Use either layout outside the checkout.

| Directory passed to the command | What the program reads |
| --- | --- |
| Original project root | Each entry in the `path` column, including the top-level `Better Russia` folder |
| Completed private reproduction directory | The same relative paths split between `input/` and `results/`. Pass their common parent. |

```sh
python3 -I -S -B better-russia/refit.py "/path/to/local-input-root"
```

In Windows PowerShell, use `py -3 -I -S -B better-russia/refit.py "D:\Research\Inputs"`. Replace the sample path with your local folder. To test only the Python and R connection, replace the path with `--self-test`. This uses synthetic data at both frequencies and does not read the study inputs.

The program verifies each SHA-256 digest and copies the files into a temporary directory. The `target` column describes this temporary layout. The [R implementation](../better-russia/code/models.R) fits 108 paths. The [scoring program](../better-russia/code/derive.py) reconstructs the statistics for 3,116 index values. The last line should report **108 independent paths, 3116 indices, 7 tables refitted**. Here “independent” refers to the separate implementation. The paths share observations. The private upstream pipeline is outside this repository.

## Troubleshooting

| Message or symptom | What to check |
| --- | --- |
| Missing or unexpected file | Start from a fresh copy. Finder metadata, open Office documents, virtual environments and untracked data files count as extra files even when ignored by Git. Keep working files elsewhere. |
| Checksum mismatch | Check the selected commit and line endings. Use a fresh checkout. For optional inputs, check the exact dated exports in the [source guide](../better-russia/DATA.md). |
| Rscript unavailable | Run the ordinary offline command. For model refits, verify that `Rscript --version` works from the same terminal. |
| Earlier instructions mention the repository root | Run all current examples from the folder containing both studies. Python 3.11+ covers the whole collection. Python 3.9+ applied to the standalone first study. The [first study guide](../from-battlefield-to-economy/README.md) lists the current commands and paths. |

Record the commit, Python version, replication route and any data vintages used. Keep outputs and any numerical results subject to data restrictions outside the repository.
