# Models and notation

[Repository home](../README.md) · [Replication guide](replication.md) · [Better Russia models](#better-russia)

## From Battlefield to Economy

### Read one estimate

[Table 1, row 1](../from-battlefield-to-economy/paper/tables.csv) gives the key `Russia`, `B01`, `2`. Look up those values under `geography`, `id`, `term` in [estimates.csv](../from-battlefield-to-economy/results/estimates.csv).

**B01** asks how monthly consumer price inflation varies with the previous month's net change in Russian-controlled area in Ukraine, holding the previous month's inflation constant. Across 44 observations (May 2022 through December 2025), an additional 1,000 km² of net gain corresponds to **+0.0243 percentage points** of inflation.

The diagnostic bounds span −0.0694 to +0.1179. Leaving out one observation at a time gives estimates from −0.0220 to +0.0264. The sign depends on which observations are included. These estimates describe an association and cannot establish causation.

### Find the right record

| File in `results/` | What it tells you |
| --- | --- |
| [estimates.csv](../from-battlefield-to-economy/results/estimates.csv) | One row per coefficient or sum of coefficients. The 212 rows cover 200 equations. `question` groups related specifications. |
| [availability.csv](../from-battlefield-to-economy/results/availability.csv) | How to reproduce each row. Match all three key fields from the example. |
| [coverage.csv](../from-battlefield-to-economy/results/coverage.csv) | Why a particular `id` has or lacks a Moscow estimate. |
| [replication.csv](../from-battlefield-to-economy/results/replication.csv) | Results of a saved replication audit. `max_abs` is the largest absolute numerical discrepancy. `PASS` applies to the recorded checks. |

**Geography.** Russia and Moscow use the same battlefield signal. Moscow city is part of the national economy, so the two estimates overlap. In the `moscow` column, `estimated` means a city estimate exists, `common` marks a shared series, `national` a national account or flow, and `unavailable` a missing comparable city series. The Moscow wage series uses a published real wage measure. The national specification uses a proxy.

### Decode the columns

- **`signal` and `outcome`** identify the predictor of interest and the response. In `territory_net:native:L1`, positive values mean net gains in Russian-controlled area. `territory_gross` measures movement in both directions.
- **Transformations.** `native` uses the recorded measure. For `cpi`, this is the monthly percentage change in the consumer price index (CPI). `diff` subtracts the preceding value, so differencing a net gain measures a change in that gain. `log` means 100 times the natural log of the successive-value ratio. `seasonal` removes the 2015–2021 average for the same calendar month.
- **Timing.** `L0` means the current period, `L1` the previous month or week, and negative lags denote future values. `h0` through `h3` place the outcome zero to three months ahead.
- **Scale.** `beta` is in `unit_y` per one `unit_x`. `1000_km2` means 1,000 km² and `100_events` means 100 events. Even in W02, where the source label contains `100km2`, the reported coefficient uses 1,000 km². Read `pct_mom` and `past_CPI_pp` in percentage points. `delta pct_yoy` is the monthly change in a year-on-year rate. `100 log ratio`, `log_points` and `log_pct_mom` use log points.
- **Design.** In the [monthly specifications](../from-battlefield-to-economy/models/specs.csv), `n` counts observations and `p` counts columns including the intercept. `term` numbers the listed predictors from 1. In a `D_*_L123` equation, terms 2–4 represent lags 1–3 and term 5 (`sum_L123`) adds their coefficients.
- **Sensitivity.** `lo` and `hi` are diagnostic interval bounds. `hmax` is the largest diagonal of the regression hat matrix, measuring the highest leverage of any observation. `loo_min` and `loo_max` give the extremes after dropping each row in turn.

### Model families

| ID | Question or comparison |
| --- | --- |
| [B00–B04](../from-battlefield-to-economy/baseline/README.md) | B00 uses lagged inflation alone. B01 adds the net balance. B02 uses the balance alone. B03 adds the differenced balance to lagged inflation. B04 fits B00 on B03's shorter calendar. |
| `C_` | Compare controls on matching dates. Stage 0 uses lagged inflation and the signal, 1 adds Brent oil and 2 also adds the ruble–dollar exchange rate. |
| `D_` · `L_` | D compares one lag with three distributed lags. L varies the outcome horizon, with or without oil and exchange-rate controls. |
| `S_` · `K_` | S changes the outcome to a price component, production, wages, unemployment, fiscal flows, expectations or trade. K examines exchange rates, interest rates, energy measures and the MOEX equity index (IMOEX). |
| `CH_` | Earlier oil prices, exchange rates, policy rates or federal expenditure predict inflation. These equations omit the territorial signal. |
| `R_` · `PR_` · `F_FUTURE` | R varies the signal, timing, inflation lags, seasonality or sample. MATCH marks a comparison on the same dates. PR compares Visua (`provider_a`) with NZZ or War Mapper (`provider_b`). F checks future signals against earlier outcomes. |
| `W01` · `W02` | W01 relates weekly inflation to previous-week event counts from the Uppsala Conflict Data Program's Georeferenced Event Dataset (GED). W02 relates weekly AI-92 gasoline price changes to the preceding week's NZZ net area change. |

### Interpret the flags

The `status` field in the estimates preserves labels from the original analysis. Use `route` in the availability file to determine which inputs you need.

| `status` | Meaning |
| --- | --- |
| `BLOCKED_DESCRIPTIVE` | Design checks precluded formal inference. Read the estimate descriptively. |
| `PENDING_FULL_ROBUSTNESS_NO_CAUSAL` | Historical label for estimates eligible for further robustness checks. It says nothing about missing files or current run progress. Causal interpretation remains unsupported. |
| `HOLD_DIAGNOSTICS` | The two main national weekly estimates remain diagnostic. |
| `DESCRIPTIVE_ONLY` | National weekly variants for descriptive comparison. |
| `RETROSPECTIVE_DESCRIPTIVE_ONLY` | Retrospective Moscow comparisons. |
| `POST_HOC_DESCRIPTIVE` | Moscow results added later for exploratory use. |
| `WITHHELD_MOEX_LOCAL_ONLY` | IMOEX numerical fields are withheld. Blank cells must stay missing. |

**Access.** [Monthly replay](../from-battlefield-to-economy/models/README.md) (`models/replay.py`, 144 rows) and `optional/maps.py` (8 rows) use bundled inputs. The [access register](../from-battlefield-to-economy/ACCESS.csv) covers the remaining routes. `local NZZ`, `local War Mapper` and `local IMOEX` require separately supplied inputs. `full archive` requires the research archive.

## Better Russia

The [paper guide](../better-russia/paper/README.md) compares observed and projected **December consumer price levels** and **annual real gross domestic product (GDP)**. The [models](../better-russia/code/models.R) use log changes from monthly consumer price indices (CPI) and quarterly year-on-year GDP indices. One seasonal cycle (`s`) is 12 months or four quarters.

| Method | Forecast rule |
| --- | --- |
| `mean4` | Average the last four log changes for the same calendar month or quarter. |
| `median4` | Take the median of those four changes. |
| `ridge` | Fit a penalized regression using lags 1 and `s` plus seasonal indicators. Use earlier forecasts when future lags are needed. |
| `huber` | Use the same predictors and penalty with a loss function that limits the influence of large residuals. |

In [statistics.json](../better-russia/results/statistics.json), `ratios` stores the observed level divided by the projection, $r_t$. The original gap is $100(r_t-1)$ percent. Setting both paths to 100 in 2021 gives a gap of $100(r_t/r_{2021}-1)$ percent. The `starts` ratios for Table 6 already use the 2021 adjustment, in the method order above. A positive gap means the observed level exceeds the projection. The gap alone cannot isolate the effect of the war.
