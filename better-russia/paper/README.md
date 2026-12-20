# Better Russia table guide

[Paper](Better_Russia_v0.2.pdf) · [Study overview](../README.md) · [Model glossary](../../docs/models.md) · [Replication guide](../../docs/replication.md)

[1 · Prices](#table-1) · [2 · Growth](#table-2) · [3 · GDP gaps](#table-3) · [4 · Published forecasts](#table-4) · [5 · Earlier errors](#table-5) · [6 · Sensitivity](#table-6) · [7 · Monthly tests](#table-7)

**What runs offline.** The [verifier](../verify.py#L33-L47) reads [statistics.json](../results/statistics.json), calls `tables.compute` and compares all 32 rows with the seven table fragments in the [LaTeX source](Better_Russia_v0.2_LaTeX.zip). This checks the calculations and printed values conditional on the supplied statistics. Rebuilding those statistics with [`derive.run`](../code/derive.py#L8-L109) requires fresh model fits, base R and [17 local files](../inputs.csv) subject to [source access conditions](../DATA.md).

**How to read a gap.** Let *r* be the observed level divided by the forecast level. The original gap is `100 × (r − 1)` percent. To compare growth from 2021, first divide *r* by the same model’s 2021 ratio. A positive gap means the observed level exceeded the forecast.

### Table 1

**December consumer prices** · p. 4 · `cpi.tex` · [`ratios.CPI`](../results/statistics.json#L459-L488) · [`compute`](../code/tables.py#L25-L28)

Each model has five December ratios, from 2021 through 2025. The first four columns report rebased gaps for 2022–2025. The last reports the original 2025 gap from a November 2021 base. These five ratios cannot establish how many consecutive months prices exceeded forecasts.

### Table 2

**Real GDP growth and recovery** · p. 5 · `output.tex` · [`gdp_relative`](../results/statistics.json#L44-L50) · [`ratios.GDP`](../results/statistics.json#L489-L519) · [`compute`](../code/tables.py#L29-L33)

The observed GDP index gives annual growth and cumulative growth since 2021, both in percent. The four forecast ratios give the smallest and largest original gaps and the count of positive gaps on each base. In 2023, GDP exceeded its 2021 level by 2.57% but exceeded none of the four rebased forecasts.

### Table 3

**Annual real GDP by model** · p. 5 · `gdp.tex` · [`ratios.GDP`](../results/statistics.json#L489-L519) · [`compute`](../code/tables.py#L25-L28)

The first four columns compare annual levels after setting each path’s 2021 average to 100. The last uses the original 2021Q3 base. The offline calculation starts with annual ratios. [Quarterly aggregation](../code/derive.py#L70-L81) takes place during the full refit.

### Table 4

**IMF and Bank of Russia projections** · p. 6 · `external.tex` · [`external.CPI` and `external.GDP`](../results/statistics.json#L2-L43) · [`compute`](../code/tables.py#L34-L38)

Each year’s first ratio refers to the IMF. The two remaining ratios, when present, give the endpoints of the Bank of Russia comparison. The check converts them to percent gaps and orders the endpoints. The Bank’s projection ends in 2024. [Compounding the published rates](../code/derive.py#L88-L92) requires the local projection inputs.

### Table 5

**Earlier forecast errors** · p. 7 · `historical.tex` · [`historical`](../results/statistics.json#L51-L376) · [`ratios`](../results/statistics.json#L458-L519) · [`compute`](../code/tables.py#L39-L43)

For each model, [`gapcount`](../code/tables.py#L13-L21) counts forecasts above the outcome and absolute log errors at least as large as in 2025 on the original base. The seven price and twelve GDP comparisons overlap. Seven early GDP comparisons use bounds, so a range gives the lowest and highest counts consistent with those bounds.

### Table 6

**Estimation period and GDP vintage** · p. 8 · `sensitivity.tex` · [`starts`](../results/statistics.json#L520-L593) · [`compute`](../code/tables.py#L58-L60)

Each row contains four rebased 2025 ratios in [model order](../code/tables.py#L4-L5). The offline step converts the stored ratios to percentages and rounds them. Changing the training period or GDP vintage requires a refit.

**Trace the Huber column.** Read the fourth value in [GDP, 1999](../results/statistics.json#L522-L527) and [GDP, 2014](../results/statistics.json#L549-L554). Applying `100 × (r − 1)` to 0.9200199 and 1.0530371 gives **−8.00%** and **+5.30%**. The −8.00% gap also appears in the rebased 2025 column of Table 3.

### Table 7

**Monthly price changes** · p. 10 · `monthly.tex` · [`moments`](../results/statistics.json#L377-L450) · [`compute`](../code/tables.py#L44-L57)

For each model, `mean` is the average of 48 monthly differences in log changes multiplied by 100. The `centered` sums of cross-products yield Bartlett standard errors. The table shows raw and Holm-adjusted *p*-values at lag 12 and raw *p*-values at lags 3 and 6. These tests concern the mean monthly difference. They cannot establish how unusual the final price gap was.
