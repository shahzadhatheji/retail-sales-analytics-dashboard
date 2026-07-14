/* ============================================================
   MetroMart Retail Sales Analytics
   Script 01: Schema Definition & Data Load
   Engine: PostgreSQL / MySQL compatible (minor type tweaks noted)
   ============================================================ */

DROP TABLE IF EXISTS sales_transactions;

CREATE TABLE sales_transactions (
    order_id            VARCHAR(15)     PRIMARY KEY,
    order_date          DATE            NOT NULL,
    customer_id         VARCHAR(10)     NOT NULL,
    customer_name       VARCHAR(100),
    gender              VARCHAR(10),
    age                 SMALLINT,
    city                VARCHAR(50)     NOT NULL,
    region              VARCHAR(50),
    category            VARCHAR(50)     NOT NULL,
    sub_category        VARCHAR(50),
    quantity            SMALLINT        NOT NULL,
    unit_price          NUMERIC(12,2),
    discount_pct        NUMERIC(5,2),
    gross_sales         NUMERIC(14,2),
    sales               NUMERIC(14,2)   NOT NULL,
    cost                NUMERIC(14,2)   NOT NULL,
    profit              NUMERIC(14,2)   NOT NULL,
    payment_method      VARCHAR(40),
    customer_segment    VARCHAR(20),
    profit_margin_pct   NUMERIC(6,2),
    order_year          SMALLINT,
    order_month         SMALLINT,
    month_name          VARCHAR(10),
    order_quarter       SMALLINT,
    day_of_week         VARCHAR(10)
);

-- Helpful indexes for the analytical queries in 02_business_insights.sql
CREATE INDEX idx_sales_date       ON sales_transactions (order_date);
CREATE INDEX idx_sales_city       ON sales_transactions (city);
CREATE INDEX idx_sales_category   ON sales_transactions (category);
CREATE INDEX idx_sales_customer   ON sales_transactions (customer_id);

/* ------------------------------------------------------------
   Bulk load from the CSV export produced by generate_data.py
   (Postgres syntax shown; for MySQL use LOAD DATA INFILE,
   for SQL Server use BULK INSERT)
   ------------------------------------------------------------ */
-- \copy sales_transactions FROM 'metromart_sales_data.csv' WITH (FORMAT csv, HEADER true);
