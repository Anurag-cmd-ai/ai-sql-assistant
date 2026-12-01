-- ============================================================
-- Reference queries for the sample t-shirt database.
-- Run these in MySQL Workbench to check the assistant's answers.
-- ============================================================
USE mystore;

-- 1. Total stock
SELECT SUM(stock_quantity) AS total_stock FROM t_shirts;

-- 2. All red Nike t-shirts
SELECT * FROM t_shirts WHERE brand = 'Nike' AND color = 'Red';

-- 3. Average price per brand
SELECT brand, ROUND(AVG(price), 2) AS avg_price FROM t_shirts GROUP BY brand;

-- 4. T-shirts with a discount above 20%
SELECT t.brand, t.color, t.size, t.price, d.pct_discount
FROM t_shirts t
JOIN discounts d ON d.t_shirt_id = t.t_shirt_id
WHERE d.pct_discount > 20;

-- 5. Price after discount
SELECT t.brand, t.color, t.size, t.price,
       ROUND(t.price * (1 - d.pct_discount / 100), 2) AS final_price
FROM t_shirts t
JOIN discounts d ON d.t_shirt_id = t.t_shirt_id;

-- 6. Five most expensive t-shirts
SELECT * FROM t_shirts ORDER BY price DESC LIMIT 5;

-- 7. Stock value per brand
SELECT brand, SUM(price * stock_quantity) AS stock_value
FROM t_shirts GROUP BY brand ORDER BY stock_value DESC;
