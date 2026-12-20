# A guide to the paper and its evidence

[Working paper](From_Battlefield_to_Economy.pdf) · [Editable manuscript](From_Battlefield_to_Economy.docx) · [Typesetting source](LaTeX.zip) · [BibTeX](citation.bib)

The paper is version 0.5. Replication package 0.5.0-rc.1 clarifies the interpretation of the common-date controls, lead checks, expanded weekly calendar and historical comparisons. Table 6 labels a flow of fixed capital formation and explains the two annual estimates. No estimates, numerical table entries, sample rules or plots were changed. Extract the LaTeX archive into a separate directory and follow its README to typeset the paper.

## Read the checks

Run commands from the [collection root](../../README.md) with Python 3.11+. On [Windows](../../docs/replication.md), replace `python3` with `py -3` or `python`.

Run `python3 -I -S -B from-battlefield-to-economy/verify.py --tables`. Each output line identifies the table, row, geography, model and term. `refitted` uses the observations bundled here. `registered` checks the printed numbers against the stored results. It does not re-estimate those rows. The comparison covers the point estimate, both diagnostic limits, and the number of observations where printed. Numbers are compared at the precision shown in the paper.

| Table | Topic | Refit offline | Checked against register | Format comparison only |
| --- | --- | ---: | ---: | ---: |
| 1 | Russia, two scales for the same coefficient | 2 | 0 | 0 |
| 2 | Russia, comparisons and controls | 8 | 2 | 0 |
| 3 | Other national outcomes and weekly models | 0 | 7 | 0 |
| 4 | Moscow, monthly inflation | 8 | 2 | 0 |
| 5 | Other Moscow outcomes | 0 | 9 | 0 |
| 6 | National expenditure | 0 | 0 | 9 |
| 7 | Moscow annual indicators | 0 | 0 | 7 |

The [row index](tables.csv) links Tables 1–5 to the [model register](../results/estimates.csv). Rows are numbered from one, omitting headers. Term 5 is the sum of three lag coefficients. Table 1 also uses the interquartile span of the territorial balance. That scaling and repeated calendar comparisons explain why the 38 printed rows do not represent 38 independent findings.

For example, row 1 in Table 2 uses Russia B01, term 2. Open the [two monthly files](../baseline/README.md) and run `python3 -I -S -B from-battlefield-to-economy/baseline/reproduce.py --json`. The estimate is printed to three decimal places in Table 2 and to four in Table 1. The `influence` records show exactly which pair reverses the sign when removed.

For the four NZZ and War Mapper rows in Tables 2 and 4, run the [map check](../optional/maps.py) with authorized files. Consult the [external input guide](../ACCESS.csv) for all 60 model contrasts outside the offline run. [Full computational replication](../research/README.md) needs the frozen archive.

## Descriptive material

Table 6 compares Rosstat releases dated 6 February and 10 April 2026. Table 7 combines Moscow annual indicators and a city estimate of gross regional product. The offline check compares the reported rows across Word and LaTeX. It does not rebuild the underlying national accounts or city statistics.

Figure 1 shows February and March 2022 for context. Comparable monthly balance observations for estimation start in April. Figure 2 compounds the IMF’s 2021 projections as a descriptive benchmark. The comparison does not identify a causal path in the absence of war. Figure 3 compares price dispersion and annual changes. All three prepared figures are included in the LaTeX archive. The offline checks verify file integrity and do not regenerate those plots or parse numbers from the PDF.

## When using a figure separately

Keep the figure caption, credits and transformations with the artwork. The standalone PDFs in LaTeX.zip depend on these captions. [Figure sources](../DATA_RIGHTS.md) and [licensing scope](../RIGHTS.md) apply independently to the author's presentation, source data and embedded fonts.

## Package checks

The command `python3 -I -S -B from-battlefield-to-economy/verify.py --strict` also rejects unexpected files and symbolic links in a clean checkout. Use a fresh clone or extracted release for this mode. Only the standalone first-study check without `--strict` permits extra local files. The collection check is always strict. The manifest checks consistency within a snapshot. To verify a downloaded copy, compare its checksum with the one supplied separately by the author.
