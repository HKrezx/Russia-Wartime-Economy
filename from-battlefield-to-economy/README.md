# From Battlefield to Economy

**Kirill Garkavtsev · Кирилл Гарькавцев**  
*Territorial Change in Ukraine and Inflation in Russia and Moscow, 2022–2025*  
Working paper 0.5 · 19 December 2026 · Replication package 0.5.0-rc.1

[Paper](paper/From_Battlefield_to_Economy.pdf) · [Word](paper/From_Battlefield_to_Economy.docx) · [LaTeX source](paper/LaTeX.zip) · [Guide to the tables](paper/README.md) · [Data access and attribution](DATA_RIGHTS.md) · [BibTeX](paper/citation.bib) · [Code and text rights](RIGHTS.md)

How is the monthly change in the area under Russian control in Ukraine associated with consumer price inflation in Russia the following month?

In 44 monthly pairs, the April–May 2022 observation accounts for 75.85% of residual variation in the territorial balance. Omitting that one pair reverses the sign of the estimate both nationally and in a retrospective analysis of Moscow city. The main regressions retain the pair with equal weight. The results do not establish a stable association or a causal effect.

## Reproduce the results

Download and extract the complete repository or clone it. Run commands from the [collection root](../README.md) with Python 3.11+. On [Windows](../docs/replication.md), replace `python3` with `py -3` or `python`. No packages, credentials or network connection are needed for this step.

```sh
python3 -I -S -B from-battlefield-to-economy/verify.py
```

Expected result · **152 of 212 contrasts in 140 of 200 equations refitted offline**. This includes 74 national and 66 Moscow equations. A contrast is one reported coefficient or sum of coefficients. Some estimates recur on identical calendars. These counts do not measure independent evidence or the percentage of the paper verified.

| Access needed | Contrasts | What runs |
| --- | ---: | --- |
| Repository only | 144 | [Monthly equations](models/README.md), including both baselines |
| Repository only | 8 | Visua side of the paired map comparisons |
| Local NZZ or War Mapper files | 4 + 4 | Alternative side of those comparisons |
| Local IMOEX file | 1 | Slope and diagnostic limits calculated locally |
| Remaining archived inputs | 51 | Other monthly series, seasonal controls and weekly designs |

See the [model and status glossary](../docs/models.md#from-battlefield-to-economy). Look up any row by geography, model ID and term in the [access register](results/availability.csv). The [estimates](results/estimates.csv) preserve the study's original status flags and one explicitly withheld numeric row. The [coverage table](results/coverage.csv) explains why some national models have no city counterpart.

[Missing inputs by model](ACCESS.csv) lists every contrast requiring an external file or the study archive. It identifies sources and observation windows. For weekly rows, `first` and `last` are the starts of the first and last seven-day outcome windows. `last_target` gives the last window’s end. Different data vintages can yield different estimates.

## Trace the paper to its inputs

```sh
python3 -I -S -B from-battlefield-to-economy/verify.py --tables
```

The check compares 54 table rows in Word and LaTeX. For the 38 regression rows in Tables 1–5, 18 are checked against fresh offline fits and 20 against saved estimates. The other 16 are descriptive rows. For those rows only the two formats are compared. The [table guide](paper/README.md) explains how these counts differ from the 212 entries in the statistical register.

## Inspect the calculations

```sh
python3 -I -S -B from-battlefield-to-economy/baseline/reproduce.py
python3 -I -S -B from-battlefield-to-economy/models/replay.py --json
python3 -I -S -B from-battlefield-to-economy/optional/maps.py
python3 -I -S -B from-battlefield-to-economy/replication/check.py
```

The [baseline fit](baseline/README.md) reads individual monthly observations and refits the two models after each of 88 single-pair deletions. The [aggregate reconstruction](replication/README.md) uses stored cross-products. The verifier compares both methods and checks every bundled monthly fit against the register. None of the repeated baseline checks increase the coverage count.

## Supply restricted data locally

Keep licensed data outside this repository. Only use files you have permission to process. Each argument below refers to a local path. Either map option can be supplied alone. Check [sources and versions](DATA_RIGHTS.md) before running.

```sh
python3 -I -S -B from-battlefield-to-economy/optional/maps.py --nzz /data/daily.csv --war-mapper /data/ukraine-monthly.csv
python3 -I -S -B from-battlefield-to-economy/optional/imoex.py /data/imoex_data.json
```

The [full M45 replay](research/README.md) needs the frozen study archive. It covers 212 contrasts and 11,204 comparisons including metadata. [Saved comparisons](results/replication.csv) are provided for inspection. The offline command validates the summary separately from its own model fits.

## Citation and reuse

Kirill Garkavtsev (2026). *From Battlefield to Economy: Territorial Change in Ukraine and Inflation in Russia and Moscow, 2022–2025*. Working paper 0.5, 19 December. [Citation metadata](CITATION.cff).

Please identify the package version and which replication route you used. [RIGHTS.md](RIGHTS.md) separates the MIT terms for code from CC BY 4.0 for the author’s writing and original graphics. The [file inventory](RIGHTS.csv) identifies mixed and source-specific materials. Check [provider terms](DATA_RIGHTS.md) before reusing data or complete figures. Keep restricted inputs and output from the IMOEX check outside the repository.
