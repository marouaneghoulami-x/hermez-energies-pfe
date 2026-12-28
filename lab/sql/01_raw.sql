-- Three schemas = three layers:
--   raw     : the files as they arrived (never changed)
--   staging : cleaned (names fixed, duplicates removed)
--   mart    : business tables: reconciliation, alerts, forecast, what the dashboard reads
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS mart;

CREATE TABLE IF NOT EXISTS raw.sales (
    date date, station text, product text,
    liters_sold numeric,             -- litres sold during the day
    price_mad numeric                -- price per litre, in dirhams
);

CREATE TABLE IF NOT EXISTS raw.tank_readings (
    date date, station text, product text,
    stock_liters numeric             -- litres in the tank, measured every morning
);

CREATE TABLE IF NOT EXISTS raw.deliveries (
    date date, station text, product text,
    delivery_note_liters numeric,    -- what the paper says was loaded at the depot
    received_liters numeric,         -- what the station measured when the truck emptied
    truck text
);

CREATE TABLE IF NOT EXISTS raw.oil_prices (
    date date,
    brent_usd numeric                -- Brent crude, USD per barrel
);
