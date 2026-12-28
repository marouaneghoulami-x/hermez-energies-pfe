-- The forecast: tomorrow's sales = average of the last 7 days (the forecast_sold column of mart.daily_tank).
-- Simple, explainable, and we can see where it breaks: the Hermez crisis (panic buying, then demand drops).

-- mart.forecast: the next days, per tank. "days_until_empty" tells logistics where to send the trucks first.
DROP TABLE IF EXISTS mart.forecast;
CREATE TABLE mart.forecast AS
WITH last AS (
    SELECT DISTINCT ON (station, product) station, product, date, stock_next_morning AS stock_now
    FROM mart.daily_tank ORDER BY station, product, date DESC
), avg7 AS (
    SELECT station, product, round(avg(sold)) AS liters_per_day
    FROM (SELECT *, row_number() OVER (PARTITION BY station, product ORDER BY date DESC) AS n
          FROM mart.daily_tank) t
    WHERE n <= 7 GROUP BY station, product
)
SELECT l.station, l.product, l.date + 1 AS forecast_from, l.stock_now, a.liters_per_day,
       round(l.stock_now / a.liters_per_day, 1) AS days_until_empty
FROM last l JOIN avg7 a USING (station, product)
ORDER BY days_until_empty;

-- mart.crisis_daily: the whole network per day, next to the oil price (the "Hermez crisis" view).
DROP TABLE IF EXISTS mart.crisis_daily;
CREATE TABLE mart.crisis_daily AS
SELECT t.date,
       sum(t.sold)                                                   AS liters_sold,
       round(avg(t.price_mad) FILTER (WHERE t.product = 'Gasoil'), 2) AS gasoil_price_mad,
       o.brent_usd
FROM mart.daily_tank t
JOIN raw.oil_prices o ON o.date = t.date
GROUP BY t.date, o.brent_usd
ORDER BY t.date;
