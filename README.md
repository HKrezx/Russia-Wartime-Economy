# From Battlefield to Economy

**Kirill Garkavtsev** · Working papers on the Russian economy, 2022–2025  
[По-русски](docs/ru.md) · [Replication guide](docs/replication.md) · [Cite the papers](docs/papers.bib)

How much can we learn about Russia’s wartime economy from monthly changes in territorial control? And how does the assessment of recovery change with the forecast used for comparison? These papers approach the same period at different time scales.

| Working paper | Read | Explore |
| :--- | :--- | :--- |
| **01 From Battlefield to Economy**<br>Territorial change in Ukraine and inflation in Russia and Moscow | [PDF](from-battlefield-to-economy/paper/From_Battlefield_to_Economy.pdf) · [Word](from-battlefield-to-economy/paper/From_Battlefield_to_Economy.docx) · [LaTeX](from-battlefield-to-economy/paper/LaTeX.zip) | [Study guide](from-battlefield-to-economy/README.md) · [Tables](from-battlefield-to-economy/paper/README.md) · [Estimates](from-battlefield-to-economy/results/estimates.csv) |
| **02 Better Russia**<br>Consumer prices and real GDP relative to alternative forecasts | [PDF](better-russia/paper/Better_Russia_v0.2.pdf) · [LaTeX](better-russia/paper/Better_Russia_v0.2_LaTeX.zip) | [Study guide](better-russia/README.md) · [Models](better-russia/code/models.R) · [Tables](better-russia/paper/README.md) |

## Explore the results

| Question | Finding | Paper | Evidence | Calculation |
| --- | --- | --- | --- | --- |
| Does territorial change predict inflation next month? | No stable association emerged. Both diagnostic intervals include zero. | [Paper 1, pp. 3–4](from-battlefield-to-economy/paper/From_Battlefield_to_Economy.pdf) | [Russia](from-battlefield-to-economy/baseline/reference.json#L33-L61) · [Moscow](from-battlefield-to-economy/baseline/reference.json#L3-L31) | [Code](from-battlefield-to-economy/baseline/reproduce.py#L101-L114) |
| Why does April 2022 matter? | Of 44 single-pair deletions, only April–May reverses both signs. Both main fits retain all 44 pairs. | [Paper 1, p. 3](from-battlefield-to-economy/paper/From_Battlefield_to_Economy.pdf) | [beta / drop_first](from-battlefield-to-economy/baseline/reference.json#L3-L61) | [Code](from-battlefield-to-economy/baseline/reproduce.py#L124-L147) |
| Did real GDP recover? | In 2023 GDP was 2.57% above 2021 but below all four forecasts rebased to 2021. | [Table 2, p. 5](better-russia/paper/README.md#table-2) | [GDP](better-russia/results/statistics.json#L44-L50) · [Ratios](better-russia/results/statistics.json#L489-L519) | [Code](better-russia/code/tables.py#L29-L33) |
| Why does the GDP comparison change sign? | The 2025 gap against Huber is −8.00% with training from 1999 and +5.30% from 2014. | [Table 6, p. 8](better-russia/paper/README.md#table-6) | [1999](better-russia/results/statistics.json#L522-L527) · [2014](better-russia/results/statistics.json#L549-L554) | [Code](better-russia/code/tables.py#L58-L60) |
| How unusual were the 2025 price errors? | On the original base, 0 of 7 earlier absolute log errors were as large for the seasonal median, versus 6 of 7 for Ridge. | [Table 5, p. 7](better-russia/paper/README.md#table-5) | [Earlier errors](better-russia/results/statistics.json#L51-L376) | [Code](better-russia/code/tables.py#L39-L43) |

In December 2025, [consumer prices](better-russia/paper/README.md#table-1) exceeded all four forecasts by 2.48% to 16.28% on a common 2021 base. Annual GDP exceeded two of the four forecasts. Neither study identifies the causal cost of the invasion.

[Models, units and status flags](docs/models.md) · [All seven Better Russia tables](better-russia/paper/README.md)

## Check both papers

Run this from the top of a clean checkout with **Python 3.11 or later**. No downloads or extra packages are needed for the offline checks.

```sh
python3 -I -S -B verify.py
```

On Windows, run `py -3 -I -S -B verify.py` or `python -I -S -B verify.py`. Read the **replication summary** at the end. Add `--tables` for the detailed logs. Both modes perform the same checks.

| Offline check | What a successful run establishes | Additional inputs |
| :--- | :--- | :--- |
| [From Battlefield to Economy](from-battlefield-to-economy/results/availability.csv) | 152 of 212 contrasts refitted across 140 equations. 54 rows compared between Word and LaTeX. | [9 contrasts require local files and 51 require archived inputs](from-battlefield-to-economy/ACCESS.csv). |
| [Better Russia](better-russia/results/statistics.json) | 32 rows in 7 tables reconstructed from derived statistics and matched to LaTeX. | [17 prepared files](better-russia/inputs.csv) and base R for fresh model fits. |

[Windows and individual runs](docs/replication.md) · [Automated checks](https://github.com/HKrezx/Russia-Wartime-Economy/actions/workflows/replication.yml) · [Rights and access](RIGHTS.md)

## Citation and access

Cite each [working paper](docs/papers.bib) you use and record the commit and replication route. This independent review copy is private. [Collection terms](RIGHTS.md) describe the proposed licences for an approved public edition. The [first study’s terms](from-battlefield-to-economy/RIGHTS.md) and [provider conditions](from-battlefield-to-economy/DATA_RIGHTS.md) apply within that study. Better Russia is shared for private review under [separate terms](better-russia/RIGHTS.md). Keep licensed inputs outside the checkout.
