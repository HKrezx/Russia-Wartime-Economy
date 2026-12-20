# Reconstruct the baseline estimates

Run commands from the [collection root](../../README.md) with Python 3.11+. On [Windows](../../docs/replication.md), replace `python3` with `py -3` or `python`.

Run `python3 -I -S -B from-battlefield-to-economy/replication/check.py`. No downloads or third-party packages are required.

The script estimates the association between the previous month's signed change in territory under Russian control in Ukraine and monthly all-items inflation. The 44 consecutive outcomes run from May 2022 through December 2025. Each geography has its own inflation lag. The model includes an intercept and uses equal weights. The Moscow analysis is retrospective.

`moments.json` contains aggregate cross-products. The column order is intercept, lagged inflation in percent and lagged territorial balance in thousands of km². Each symmetric matrix is stored by lower rows in the order 11, 21, 22, 31, 32, 33. The solver uses the Gram matrix and the outcome cross-products to recover OLS. The territorial slope is in percentage points per 1,000 km².

For each observation, the HC3 score is its regressor vector times its residual divided by one minus its leverage. The first score matrix sums the outer products of these scores. The other three sum lagged outer products and their transposes. Bartlett weights of 1, 0.75, 0.5 and 0.25 form the middle matrix of the covariance estimator. The first diagonal entry at lag zero equals the sum of squared leave-one-out prediction errors (PRESS). The program computes the Student critical value with 41 degrees of freedom and rescales the results to the interquartile span of the territorial balance.

The reported intervals are diagnostic. High leverage precludes formal inference under the study plan. The two geographies overlap. This check reconstructs the estimates conditional on the supplied moments. It cannot verify the original observations, recompute individual leverages or reproduce the full sensitivity analysis. For a separate fit from monthly observations see [the baseline package](../baseline/README.md).
