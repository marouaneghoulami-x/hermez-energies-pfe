-- mart.alerts: the business rules. One row per alert.
-- Thresholds are illustrative (for teaching): in a real company, the operations team decides them.
DROP TABLE IF EXISTS mart.alerts;

CREATE TABLE mart.alerts AS
WITH rolling AS (
    SELECT *,
           sum(variance) OVER (PARTITION BY station, product ORDER BY date
                               ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS variance_7d
    FROM mart.daily_tank
)
-- 1. Leak suspected: more than 500 litres missing over the last 7 days
SELECT date, station, product, '💧 Leak suspected' AS alert,
       round(variance_7d) AS liters, 'missing over 7 days' AS detail
FROM rolling WHERE variance_7d <= -500
UNION ALL
-- 2. Short delivery: the station received less than the delivery note (theft or error during transport)
SELECT date, station, product, '🚚 Short delivery',
       received_liters - delivery_note_liters, 'truck ' || truck
FROM staging.deliveries WHERE received_liters < delivery_note_liters - 100
UNION ALL
-- 3. Run-out risk: stock this morning + today's delivery < 1 day of sales (according to the forecast)
SELECT date, station, product, '⛽ Run-out risk',
       stock_morning + received, round((stock_morning + received) / forecast_sold, 1) || ' days of sales left'
FROM rolling WHERE forecast_sold > 0 AND stock_morning + received < forecast_sold
ORDER BY date, station;
