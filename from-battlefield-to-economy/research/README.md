# Replay the archived independent computation

The [source archive](analysis-source.zip) contains 130 analysis programs, checks and specifications in their study paths. It preserves modules 08–34B, with the Russian author spelling corrected in the module 25 catalogue. The superseded manuscript generator is omitted. See the [current LaTeX source](../paper/LaTeX.zip) for the paper. Keep any extraction separate from a working archive. Historical labels such as PRIVATE and HOLD describe the original study stages. They remain in the archived code so the input hashes and decision rules are preserved. For current access instructions see [the data guide](../DATA_RIGHTS.md).

| Modules | Contents |
| --- | --- |
| 08–16 | Monthly baselines, diagnostics, sensitivity analyses and weekly designs |
| 18–23 | Stability, inference rules, historical models and multiplicity |
| 25, 27, 28 | National register, economic scale, historical projections, expenditure and prices |
| 31, 32, 34, 34B | Retrospective Moscow analyses, data checks and calendar alignment |
| 33 | Independent calculations of coefficients, intervals, influences and selected diagnostics |

## Local procedure

Use a trusted copy of the complete frozen private project in its original directory layout. Only run this locally, outside hosted CI. Run commands from the [collection root](../../README.md) with Python 3.11+. On [Windows](../../docs/replication.md), replace `python3` with `py -3` or `python`. Verify prerequisites first. Replace `/data/study` with the archive root.

```sh
python3 -I -B from-battlefield-to-economy/research/full_check.py --archive /data/study --code-zip from-battlefield-to-economy/research/analysis-source.zip --check-only
python3 -I -B from-battlefield-to-economy/research/full_check.py --archive /data/study --code-zip from-battlefield-to-economy/research/analysis-source.zip
```

The input check uses the standard library. The calculation requires Python 3.11+ with NumPy and SciPy installed in the selected environment. The reference environment is macOS arm64, Python 3.13.7, NumPy 2.3.4 and SciPy 1.16.3. The [runner](full_check.py) verifies [104 fingerprints](inputs.json), stages the files in a fresh temporary directory and runs both M45 calculations. The ZIP supplies 11 scripts and two design documents. The other 91 inputs include reference results and method files as well as data. Omit `--code-zip` to take all 104 inputs from the local archive. A later source download may not match the frozen release.

`PASS_BYTE_EXACT` means both jobs matched the reference outputs byte for byte. `PASS_NUMERICAL_ONLY` means the numerical checks passed with a different environment or output identity. Missing, altered or inconsistent dependencies fail before the calculations. Do not disable these checks to accommodate a different data vintage.

The independent implementation used QR and calendar distances. The analyst had seen the earlier findings. The inputs, calendars, statistical rules and resampling seeds are shared. The 11,136 main and 68 labour comparisons cover 212 contrasts in 200 equations and additional diagnostics. They include repeated values, labels and dates. The Word checks in [the summary](../results/replication.csv) refer to the first manuscript. These jobs do not collect data anew, repeat every stationarity or stress test, or render the current paper. They are a computational replication within the project.

## Reusing an archived program

Keep [the MIT notice](../LICENSES/MIT.txt) with copies or substantial portions of the covered programs. The [file inventory](../RIGHTS.csv) records the scope for each archive member. The original source ZIP remains byte-identical to the tested archive to preserve the M45 verification. Review [the rights notice](../RIGHTS.md) and [input terms](../DATA_RIGHTS.md) separately.
