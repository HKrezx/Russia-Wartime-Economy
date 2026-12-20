# Monthly model replay

Run commands from the [collection root](../../README.md) with Python 3.11+. On [Windows](../../docs/replication.md), replace `python3` with `py -3` or `python`.

Run `python3 -I -S -B from-battlefield-to-economy/models/replay.py`. Add `--json` to inspect each of the 144 fitted contrasts across 132 equations. The source of the [70 distinct specifications](specs.csv) is the locked M27 register. Geography is determined by the [result keys](../results/estimates.csv). Where applicable, the Moscow equation substitutes the city inflation series on the same calendar. The selection rule is coverage of all input fields and transformations in the permitted extracts. Sign and statistical significance play no part.

## Read the design

1. Use [the monthly baseline files](../baseline/README.md) and [the supplementary inputs](inputs.csv). A blank means the cell is unused. It must never be treated as zero. For same-month specifications the final December 2025 balance is in the supplementary file. No lagged baseline observation uses this extension.
2. Form one design row for each month from `first` to `last` inclusive. For each token, `Lk` refers to k calendar months earlier. `native` uses the level, `diff` subtracts its preceding value, and `log` is 100 times the natural log of the ratio to that preceding value. Evaluate the outcome at the row month plus `horizon` before applying its token.
3. Include a constant as column zero and read the other regressors in the order listed. `term` indexes these columns. In a five-column distributed-lag equation term 5 is the sum of coefficients 2 through 4.
4. Calculate OLS by reorthogonalized QR. Divide residuals by one minus leverage before applying calendar Bartlett weights, reaching zero at `bartlett_zero_at`. Use the two-sided Student cut-off with `n − p` degrees of freedom. Leave-one-out extremes use the exact one-row deletion formula for the fixed design.
5. Compare the sample size, slope or sum, both diagnostic limits, maximum leverage and both deletion extremes with the frozen register. The absolute tolerance is 10⁻⁸. The checks do not promote blocked results to formal inference.

## Units

Net and gross movements are stored in km² and divided by 1,000 for estimation. UCDP event counts are divided by 100. Inflation is a monthly percentage change. Brent is USD per barrel, the exchange rate is RUB per USD, the policy rate is percent per annum, household expectations are percent over the next 12 months and EU trade flows are EUR million. See [field sources and transformations](../DATA_RIGHTS.md).

The separate [map script](../optional/maps.py) adds eight matched-calendar Visua rows. It accepts licensed files for eight additional rows. Both the available and unavailable sides of these comparisons remain visible in the access register.
