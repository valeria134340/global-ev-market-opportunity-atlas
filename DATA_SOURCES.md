# Data sources, measurements and checks

## Source and revision

- **Publisher:** International Energy Agency, [Global EV Outlook 2025, EV data by country](https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Workbook used:** `GEVO_EV_2025` worksheet, v1.2 dated 25 July 2025 according to the workbook's Notes sheet. The [pinned public mirror](https://github.com/WRicd/IEA-Data-Project/blob/a4481fe8d90db6390605df3cffd7d4b1f924135e/data/raw/IEA-EV-Data-2025.xlsx) was used for retrieval. The official data product page is the source for the licence and publisher attribution. The workbook SHA-256 is `309c6342bb730d1b565553b6f57f6ef7a5f436d164af81dbcc6a2dc8ab35699d`. The file was not independently hash-matched to a direct IEA download.
- **Included extract:** [iea_2025_six_markets.csv](data/iea_2025_six_markets.csv), 30 unique market-years, eight source values per row. Source workbook remains available through the publisher and the pinned mirror.

## Measurement

| Field | Definition |
| --- | --- |
| `bev_sales`, `phev_sales` | Historical annual passenger-car sales in vehicles. |
| `bev_stock`, `phev_stock` | Historical electric passenger-car stock in vehicles. |
| `sales_share_pct`, `stock_share_pct` | IEA's published EV shares of all passenger-car sales and stock, respectively. |
| `slow_points`, `fast_points` | The workbook's publicly available slow and fast charging points. The published 2025 edition provides these two series for the extract. |
| Calculated sales and stock | Add BEV and PHEV counts for each measure. The source rounds values, so sums are approximate. |
| Calculated charging density | Add public slow and fast point counts, divide by the selected electric passenger-car stock, and multiply by 1,000. The numerator counts public points across users. |

Changes to the source consist of filtering the six historical markets and 2020–2024, mapping USA to United States, selecting the eight source measures, reshaping to one market-year per row, and computing totals, ratios and changes in the analysis. All charts and SQL outputs are original analyses based on this extract. No data from a later edition enter the public report.

## Validation and optional workbook check

The standard command verifies all 30 expected keys, zero missing or invalid measures, and SQL–pandas agreement for the market summaries and annual France–US drill-down. The row-level comparisons also preserve missing prior-year results at the 2020 baseline.

Download the pinned v1.2 file from the mirror, then run this from the repository root:

```sh
python atlas.py --workbook /path/to/IEA-EV-Data-2025.xlsx
```

The optional run checks the fingerprint and compares all 240 numerical inputs with the extracted workbook values before building the report.

## Attribution and responsibility

IEA (2025), *Global EV Outlook 2025*, EV data by country, [product page](https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This is a work derived by valeria134340 from IEA material and valeria134340 is solely liable and responsible for this derived work. The derived work is not endorsed by the IEA or its Member countries in any manner. See the [IEA CC-licensed content notice](https://www.iea.org/terms/creative-commons-cc-licenses).
