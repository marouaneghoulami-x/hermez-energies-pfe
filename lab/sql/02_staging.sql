-- staging: one clean version of each source.
-- Station names arrive as "CASABLANCA", "Fes"... -> one spelling: initcap + accents fixed.

DROP TABLE IF EXISTS staging.sales;
CREATE TABLE staging.sales AS
SELECT DISTINCT                                          -- the same row exported twice -> kept once
    date,
    replace(initcap(trim(station)), 'Fes', 'Fès') AS station,
    product, liters_sold, price_mad
FROM raw.sales;

DROP TABLE IF EXISTS staging.tank_readings;
CREATE TABLE staging.tank_readings AS
SELECT DISTINCT
    date,
    replace(initcap(trim(station)), 'Fes', 'Fès') AS station,
    product, stock_liters
FROM raw.tank_readings;

DROP TABLE IF EXISTS staging.deliveries;
CREATE TABLE staging.deliveries AS
SELECT DISTINCT
    date,
    replace(initcap(trim(station)), 'Fes', 'Fès') AS station,
    product, delivery_note_liters, received_liters, truck
FROM raw.deliveries;
