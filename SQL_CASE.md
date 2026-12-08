# From observation to SQL verification

**Question:** France and the United States each added public charging points. When did their public charging density diverge?

The [trend chart](report/charging-density.png) shows that public points per 1,000 electric cars rose in France from 78.0 in 2020 to 86.9 in 2024 and fell in the United States from 56.3 to 30.6. The annual [SQLite query](sql/france_us_drilldown.sql) uses `LAG` partitioned by market to compare each point count and fleet size with its prior-year value. The growth gap is point growth minus fleet growth. Density changes are measured in points per 1,000 cars.

| Market | Year | Public point growth | EV stock growth | Change in points per 1,000 cars |
| --- | ---: | ---: | ---: | ---: |
| France | 2021 | +60.1% | +68.2% | −3.8 |
| France | 2022 | +65.8% | +41.9% | +12.5 |
| France | 2023 | +30.8% | +49.5% | −10.9 |
| France | 2024 | +27.7% | +11.5% | +11.1 |
| United States | 2021 | +15.3% | +27.6% | −5.4 |
| United States | 2022 | +14.2% | +35.6% | −8.0 |
| United States | 2023 | +24.0% | +59.5% | −9.5 |
| United States | 2024 | +20.6% | +31.2% | −2.7 |

The largest annual US drop was in 2023, when stock increased about 59.5% and points grew about 24.0%. France also fell that year. Its 2024 recovery came as public point growth exceeded fleet growth by 16.3 percentage points. The arithmetic explains how the density measure moved. It does not explain what drove sales or charger installations.

To reproduce, run `python atlas.py` and open the annual SQL table in `report/index.html`. The script checks the complete SQL result against an independent pandas calculation. Read the [data notes and licence](DATA_SOURCES.md) for the source revision and measurement boundaries.
