# Monthly replication of the two baseline equations

Run commands from the [collection root](../../README.md) with Python 3.11+. On [Windows](../../docs/replication.md), replace `python3` with `py -3` or `python`. The baseline files work offline. No packages need to be installed.

```sh
python3 -I -S -B from-battlefield-to-economy/baseline/reproduce.py
python3 -I -S -B from-battlefield-to-economy/baseline/reproduce.py --json
```

The first command reports the estimates and checks them against [the reference values](reference.json). The second prints machine-readable results with 44 influence records for each geography. Every omission deletes a fixed pair after forming the lags. The script does not read the aggregate matrices. It checks ordered months, units through column names, finite values and SHA-256 of both CSV files after normalizing Windows line endings.

## Observations and attribution

**[Territorial balances](balances.csv).** [DeepState Map](https://deepstatemap.live) (2026), processed by Pavlo Krasnomovets, visua.no. [Monthly net territorial change](https://visua.no/en/charts/deepstate-monthly-change/), [CSV link](https://visua.no/data/deepstate-monthly-change.csv), data as of 30 November 2026. Visua labels its processed series [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The author selected April 2022 through November 2025, renamed the measurement column and formatted values to two decimals. A positive value means a net increase in area under Russian control in Ukraine. This extract excludes the first two mixed-source observations. The licence for the processed series does not apply to the underlying maps or to the price file. No endorsement is implied. Later versions changed historical values, particularly for April 2022. The original complete CSV has SHA-256 `a4eff6720bfee562fd1943265370809812a13c0530f6ba21107119f54fc538da`.

**[Inflation](inflation.csv).** Source: [Bank of Russia, regional consumer prices, reg_cpd.xlsx](https://www.cbr.ru/Content/Document/File/175223/reg_cpd.xlsx), using Rosstat statistics. Retrieved 14 December 2026, workbook SHA-256 `765feb46920ebd600df190bd47e9118ab5f3eb17dfbcb6df9ebd94610c4dd5f7`. From sheet “мм”, the rows “Россия” and “Москва” are transposed and restricted to April 2022 through December 2025. Values are monthly percentage changes, unadjusted, printed to two decimals. Moscow means the federal city. These rates match the study's Rosstat EMISS 31074 all-items index less 100 throughout this window to within 10⁻⁸ percentage points. The rates have already been converted. Retain the source hyperlink and consult the [Bank of Russia terms](https://www.cbr.ru/about/). These observations are for this noncommercial research replication. No additional licence is granted for the Bank's materials.

## Design

For each geography, regress current inflation on a constant, last month's inflation and last month's signed balance in thousands of km². The outcomes cover May 2022 through December 2025. The full estimate uses all 44 pairs with equal weights. The code residualizes the balance on the constant and inflation lag. Its squared residuals divided by their sum measure each observation's contribution to the remaining territorial variation. Leverage accounts for all three regressors. The April to May 2022 pair has the highest leverage. Both slopes reverse sign when that pair is deleted.

The uncertainty calculation divides residuals by one minus leverage (HC3), then applies Bartlett weights of 1, 0.75, 0.5 and 0.25 at calendar lags 0 to 3, with both directions counted for positive lags. The script computes a two-sided Student cut-off with 41 residual degrees of freedom. It also checks one- and six-lag standard errors, linear-interpolated interquartile scaling and the first and last 35 pairs with controls refitted. The latter windows overlap.

The study's leverage threshold of 0.80 blocks formal inference. Limits are diagnostic. The Moscow comparison is retrospective, uses the same territorial series and overlaps the national index. This module covers two baseline regressions and selected sensitivities. The paper's other models, random block resampling and archival source collection are separate tasks.
