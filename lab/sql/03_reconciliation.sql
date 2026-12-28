-- mart.daily_tank: the heart of the project, one row per tank (station + product) and day.
--
--   expected stock tomorrow morning = stock this morning + litres received - litres sold
--   variance                        = measured stock tomorrow morning - expected
--
-- A variance close to 0 is normal (gauges and temperature: a few litres).
-- A variance that stays negative night after night = fuel that disappears.
DROP TABLE IF EXISTS mart.daily_tank;

CREATE TABLE mart.daily_tank AS
WITH days AS (
    SELECT station, product, date,
           stock_liters AS stock_morning,
           lead(stock_liters) OVER (PARTITION BY station, product ORDER BY date) AS stock_next_morning
    FROM staging.tank_readings
),
joined AS (
    SELECT d.station, d.product, d.date, d.stock_morning, d.stock_next_morning,
           coalesce(v.received_liters, 0) AS received,
           coalesce(s.liters_sold, 0)     AS sold,
           s.price_mad
    FROM days d
    LEFT JOIN staging.sales s      ON s.station = d.station AND s.product = d.product AND s.date = d.date
    LEFT JOIN staging.deliveries v ON v.station = d.station AND v.product = d.product AND v.date = d.date
)
SELECT
    station, product, date, stock_morning, received, sold, price_mad,
    stock_morning + received - sold                        AS expected_next_morning,
    stock_next_morning,
    stock_next_morning - (stock_morning + received - sold) AS variance,
    -- the simplest forecast: the average of the 7 previous days
    round(avg(sold) OVER (PARTITION BY station, product ORDER BY date
                          ROWS BETWEEN 7 PRECEDING AND 1 PRECEDING)) AS forecast_sold
FROM joined
WHERE stock_next_morning IS NOT NULL       -- the last day has no "tomorrow" yet
ORDER BY station, product, date;
