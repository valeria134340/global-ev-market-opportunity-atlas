-- Join 1 July 2026 public EVSE with the preceding quarter-end licensed fleet.
-- The input tables contain England lower-tier and single-tier authorities only.
SELECT c.code, c.authority, c.public_chargers, v.plug_in_cars, v.company_cars, v.private_cars,
       1000.0 * c.public_chargers / NULLIF(v.plug_in_cars, 0)
           AS chargers_per_1000_cars,
       1000.0 * c.public_chargers / NULLIF(v.private_cars, 0)
           AS chargers_per_1000_private_cars
FROM public_charging AS c
JOIN licensed_cars AS v USING (code)
WHERE v.plug_in_cars > 0
ORDER BY chargers_per_1000_cars DESC, c.code;

