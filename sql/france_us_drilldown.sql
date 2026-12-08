-- The difference in the two growth rates shows which grew faster.
-- The density change column expresses the result in points per 1,000 cars.
WITH yearly AS (
    SELECT country, year, ev_stock, public_points,
           1000.0 * public_points / ev_stock AS density
    FROM market
    WHERE country IN ('France', 'United States')
),
previous AS (
    SELECT *,
           LAG(ev_stock) OVER sequence AS prior_stock,
           LAG(public_points) OVER sequence AS prior_points,
           LAG(density) OVER sequence AS prior_density
    FROM yearly
    WINDOW sequence AS (PARTITION BY country ORDER BY year)
)
SELECT country, year, public_points, ev_stock, density,
       100.0 * (1.0 * public_points / prior_points - 1) AS points_yoy_pct,
       100.0 * (1.0 * ev_stock / prior_stock - 1) AS stock_yoy_pct,
       100.0 * (1.0 * public_points / prior_points - 1.0 * ev_stock / prior_stock)
           AS growth_gap_pp,
       density - prior_density AS density_change
FROM previous
ORDER BY country, year;
