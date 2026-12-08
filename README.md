# 六国电动乘用车市场与公共充电 | Global EV Market Opportunity Atlas

[中文研究报告](REPORT.zh-CN.md) · [English](#english) · [Power BI 下载](power-bi/EV_Market_Dashboard_Open.pbix)

**六国对比 · 2020–2024 年 · IEA 开放历史数据**

项目分析电动车普及速度与公共充电建设是否同步。2024 年中国的电动乘用车销量约 1,130 万辆，挪威的销量渗透率为 92%。六个市场的公共充电点位都增加了，但只有法国的每千辆车点位数上升。[中文报告](REPORT.zh-CN.md)含图表、法美逐年对比和指标解释，直接在浏览器里阅读。

**项目内容** · Python 数据整理与校验 · SQLite 同比分析 · Power BI 交互看板（四张图和年份筛选器）

**研究专题** · [六国市场发展条件评估](REPORT.zh-CN.md#六国市场发展条件评估) · [销量趋势回测](REPORT.zh-CN.md#销量趋势的一年期回测) · [六国纯电与插混销量结构、英格兰地方公共充电](extensions/README.md) · [English summary](extensions/README.md#english-summary)

## English


**Portfolio case study · Six markets · 2020–2024 · Real open data**

How quickly did electric cars gain market share, and did public charging expand at the same pace as the electric car fleet? A reproducible comparison of China, France, Germany, Norway, the United Kingdom and the United States.

## Three findings

- **Market scale and adoption tell different stories.** China sold about 11.3 million electric cars in 2024. Norway led the six markets in share of new car sales, at 92%.
- **Public charging expanded while density fell in five markets.** France was the exception. From 2020 to 2024, public points per 1,000 electric cars rose from 78.0 to 86.9 in France and fell from 56.3 to 30.6 in the United States.
- **The annual path matters.** France's density fell sharply in 2023, then recovered in 2024 as points grew 27.7% and the fleet grew 11.5%. In the US, fleet growth outpaced point growth every year from 2021 to 2024. See the [annual SQL case](SQL_CASE.md).

**Market readiness.** China ranks first in both scenarios. The United Kingdom ranks second with an emphasis on sales growth, while France ranks second when public charging density receives the most weight. [Methods and comparison](REPORT.zh-CN.md#六国市场发展条件评估) · [Ranking chart](report/market-readiness.png) · [Results CSV](report/market-readiness.csv)

**One-year sales backtest.** In 2024, the recent-trend rule reduced the six-market average absolute error, but beat the carry-forward baseline in only two markets. For 2025, it was closer to published sales in China, while carry-forward was closer in the United States. [Report](REPORT.zh-CN.md#销量趋势的一年期回测) · [Results CSV](report/sales-backtest.csv)

## Four market charts

Select a chart to open it at full size.

| EV adoption | Public charging |
| --- | --- |
| [![Six-market electric car sales share, 2020–2024](report/sales-share.png)](report/sales-share.png) | [![Public charging density across six EV markets, 2020–2024](report/charging-density.png)](report/charging-density.png) |
| [![Electric car sales growth in 2024](report/sales-growth.png)](report/sales-growth.png) | [![Public charging growth versus electric car fleet growth in 2024](report/charging-growth.png)](report/charging-growth.png) |

[Full report source](report/index.html). To view the styled report without a web host, clone or download this folder and open `report/index.html` in a browser.

## Power BI dashboard

[Download the Power BI report](power-bi/EV_Market_Dashboard_Open.pbix) and open it in Power BI Desktop.
The dashboard includes four visuals and a year slicer for the 2020–2024 open-data comparison.

To refresh on another computer, download the [Power BI-compatible CSV](power-bi/ev_market_analysis_ready_open.csv)
and repoint the existing Power Query source to where you saved it before applying changes.
The compatibility CSV uses the same IEA 2025 extract and retains the report's field names.
The ultra-fast column is blank because this extract has no separate ultra-fast series.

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
