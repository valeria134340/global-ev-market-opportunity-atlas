# Global EV Market Opportunity Atlas

**Portfolio case study · Six markets · 2020–2024 · Real open data**

How quickly did electric cars gain market share, and did public charging expand at the same pace as the electric car fleet? A reproducible comparison of China, France, Germany, Norway, the United Kingdom and the United States.

## Three findings

- **Market scale and adoption tell different stories.** China sold about 11.3 million electric cars in 2024. Norway led the six markets in share of new car sales, at 92%.
- **Public charging expanded while density fell in five markets.** France was the exception. From 2020 to 2024, public points per 1,000 electric cars rose from 78.0 to 86.9 in France and fell from 56.3 to 30.6 in the United States.
- **The annual path matters.** France's density fell sharply in 2023, then recovered in 2024 as points grew 27.7% and the fleet grew 11.5%. In the US, fleet growth outpaced point growth every year from 2021 to 2024. See the [annual SQL case](SQL_CASE.md).

![Six-market electric car sales share, 2020–2024](report/sales-share.png)

![Public charging density across six EV markets, 2020–2024](report/charging-density.png)

[Sales growth chart](report/sales-growth.png) · [Charging vs. fleet growth chart](report/charging-growth.png) · [Full report source](report/index.html). To view the styled report without a web host, clone or download this folder and open `report/index.html` in a browser.

## How the evidence was built

The project filters historical observations from IEA's *Global EV Outlook 2025*, selects six markets, standardises the US label, and reshapes eight series into [one row per market-year](data/iea_2025_six_markets.csv). Python checks coverage, duplicates, finite values, share ranges and nonzero denominators. SQLite and pandas independently reproduce the six market summaries and all ten rows of the France–US comparison. See the [source and measurement notes](DATA_SOURCES.md), the [quality-check query](sql/quality_checks.sql) and the [market and period comparison](sql/market_comparison.sql).

The charging-density measure counts public points per 1,000 battery electric and plug-in hybrid passenger cars. Market screening can use it to find cases for follow-up. Local accessibility also depends on where the points are, their power and reliability, and access to home charging.

## Reproduce the report

Use Python 3.13 with pandas and Matplotlib. The Conda environment additionally includes openpyxl for the optional workbook check.

```sh
conda env create -f environment.yml
conda activate ev-atlas
python atlas.py
```

The bundled 30-row extract is sufficient for a full rebuild. To verify its 240 inputs against the pinned upstream workbook, follow [DATA_SOURCES.md](DATA_SOURCES.md).

**Data attribution** — IEA (2025), *Global EV Outlook 2025*, EV data by country, [product page](https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Extracted, reshaped and analysed by valeria134340. This is a work derived by valeria134340 from IEA material and valeria134340 is solely liable and responsible for this derived work. The derived work is not endorsed by the IEA or its Member countries in any manner.
