SELECT COUNT(*) AS country_years,
       COUNT(DISTINCT country) AS countries,
       MIN(year) AS first_year,
       MAX(year) AS last_year,
       SUM(CASE WHEN ev_stock <= 0 OR public_points <= 0 OR ev_sales <= 0
                THEN 1 ELSE 0 END) AS invalid_denominators,
       SUM(CASE WHEN sales_share_pct NOT BETWEEN 0 AND 100
                THEN 1 ELSE 0 END) AS invalid_shares
FROM market;
