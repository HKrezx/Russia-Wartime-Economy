# Better Russia

**What Recovered in Russia? Consumer Prices and Real GDP Relative to Alternative Forecasts, 2022–2025**  
Kirill Garkavtsev · Working paper 0.2 · 20 December 2026

[Read the paper](paper/Better_Russia_v0.2.pdf) · [LaTeX source](paper/Better_Russia_v0.2_LaTeX.zip) · [Data and access](DATA.md) · [Rights and reuse](RIGHTS.md) · [BibTeX](../docs/papers.bib) · [Both papers](../README.md)

## What recovered?

Russia’s annual real GDP exceeded its 2021 level in 2023. Whether it also caught up with a projected path depends on the forecasting method. Consumer prices exceeded every primary projection in December 2025.

![Observed 2025 levels relative to four forecasts. Consumer prices exceeded projections by 2.48% to 16.28%. Real GDP was 1.70% above the seasonal mean and 0.09% above the median, but 4.94% below Ridge and 8.00% below Huber.](results/gaps.svg)

**Reading the figure.** Each series is set to 100 in 2021. A positive gap means the observed level exceeded the forecast. These are differences in levels. The price comparison refers to December and the GDP comparison covers the year. [Source data](results/statistics.json) · Table 6, primary histories starting in 2006 for prices and 1999 for GDP.

**Why the benchmark matters.** Starting the estimation history in 2014 changes the Huber GDP gap from −8.00% to +5.30%. Both seasonal rules use the final four observations per season, so moving the start date leaves their primary forecasts unchanged. The comparison uses pre-2022 observations and revised GDP data. It cannot establish the causal cost of the invasion.

## Reproduce the tables

See the [guide to all seven tables](paper/README.md) and [model glossary](../docs/models.md#better-russia). Run the command from the [collection root](../README.md) with Python 3.11+. On Windows replace `python3` with `py -3` or `python`.

```sh
python3 -I -S -B better-russia/verify.py
```

The offline check verifies the inventory and reconstructs 32 rows in seven tables from [derived statistics](results/statistics.json). It compares them to the manuscript’s LaTeX fragments. Some ratios are direct inputs, so agreement alone cannot validate the original measurements. This step requires no network access or R installation.

| Question | Where to look |
| --- | --- |
| Which series and dates were used? | [Data guide](DATA.md) · [Price releases](price-releases.csv) · [Input fingerprints](inputs.csv) |
| How are forecasts fitted? | [Four methods in R](code/models.R) · [Training calendar](refit.py) |
| How are forecast errors evaluated? | [Scoring](code/derive.py) · [Table calculations](code/tables.py) |
| How can I re-estimate the models? | [Instructions for local inputs](../docs/replication.md) · Requires base R and the 17 exact files. |

The full upstream data pipeline is kept separately. This working paper and its code are for [private review](RIGHTS.md). The [file register](RIGHTS.csv) identifies the proposed terms for a separately approved public edition. The terms of the [first study](../from-battlefield-to-economy/RIGHTS.md) apply only to that study. No third-party data rights are conveyed.
