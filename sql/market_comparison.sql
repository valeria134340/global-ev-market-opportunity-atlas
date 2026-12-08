WITH previous AS (
    SELECT *,
           LAG(ev_sales) OVER (PARTITION BY country ORDER BY year) AS previous_sales,
           FIRST_VALUE(ev_stock) OVER (PARTITION BY country ORDER BY year) AS baseline_stock,
           FIRST_VALUE(public_points) OVER (PARTITION BY country ORDER BY year) AS baseline_points
    FROM market
)
SELECT country, ev_sales, sales_share_pct,
       100.0 * (1.0 * ev_sales / previous_sales - 1) AS sales_yoy_pct,
       100.0 * (1.0 * ev_stock / baseline_stock - 1) AS stock_growth_pct,
       100.0 * (1.0 * public_points / baseline_points - 1) AS point_growth_pct,
       1000.0 * baseline_points / baseline_stock AS density_start,
       1000.0 * public_points / ev_stock AS density_end
FROM previous
WHERE year = (SELECT MAX(year) FROM market)
ORDER BY ev_sales DESC, country;
