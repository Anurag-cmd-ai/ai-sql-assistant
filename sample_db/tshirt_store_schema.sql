-- ============================================================
-- SAMPLE REFERENCE DATABASE: t-shirt store (for testing only)
-- Run this ONCE in MySQL Workbench to try the AI-Powered SQL Assistant.
-- Creates the database, tables, sample data and a read-only user.
-- To use your own database instead, skip this file and change DB_* in .env
-- ============================================================

DROP DATABASE IF EXISTS mystore;
CREATE DATABASE mystore;
USE mystore;

-- ---------- Table 1: t_shirts ----------
CREATE TABLE t_shirts (
    t_shirt_id     INT AUTO_INCREMENT PRIMARY KEY,
    brand          ENUM('Van Heusen', 'Levi', 'Nike', 'Adidas') NOT NULL,
    color          ENUM('Red', 'Blue', 'Black', 'White') NOT NULL,
    size           ENUM('XS', 'S', 'M', 'L', 'XL') NOT NULL,
    price          INT CHECK (price BETWEEN 10 AND 50),
    stock_quantity INT NOT NULL,
    UNIQUE KEY brand_color_size (brand, color, size)
);

-- ---------- Table 2: discounts ----------
CREATE TABLE discounts (
    discount_id  INT AUTO_INCREMENT PRIMARY KEY,
    t_shirt_id   INT NOT NULL,
    pct_discount DECIMAL(5,2) CHECK (pct_discount BETWEEN 0 AND 100),
    FOREIGN KEY (t_shirt_id) REFERENCES t_shirts(t_shirt_id)
);

-- ---------- Sample data ----------
-- Every brand x color x size = 4 x 4 x 5 = 80 rows
-- with random price (10-50) and random stock (10-100)
INSERT INTO t_shirts (brand, color, size, price, stock_quantity)
SELECT b.brand, c.color, s.size,
       FLOOR(10 + RAND() * 41),
       FLOOR(10 + RAND() * 91)
FROM (SELECT 'Van Heusen' AS brand UNION ALL SELECT 'Levi'
      UNION ALL SELECT 'Nike' UNION ALL SELECT 'Adidas') AS b
CROSS JOIN (SELECT 'Red' AS color UNION ALL SELECT 'Blue'
            UNION ALL SELECT 'Black' UNION ALL SELECT 'White') AS c
CROSS JOIN (SELECT 'XS' AS size UNION ALL SELECT 'S' UNION ALL SELECT 'M'
            UNION ALL SELECT 'L' UNION ALL SELECT 'XL') AS s;

-- Discounts (5% to 45%) for the first 10 t-shirts
INSERT INTO discounts (t_shirt_id, pct_discount)
SELECT t_shirt_id, 5 + 5 * (t_shirt_id MOD 9)
FROM t_shirts
ORDER BY t_shirt_id
LIMIT 10;

-- ---------- Read-only user for the app ----------
-- CHANGE THE PASSWORD, and use the same one in your .env file
CREATE USER IF NOT EXISTS 'mystore_ro'@'localhost' IDENTIFIED BY 'change_me_please';
GRANT SELECT ON mystore.* TO 'mystore_ro'@'localhost';
FLUSH PRIVILEGES;

-- ---------- Quick check ----------
SELECT COUNT(*) AS total_tshirts   FROM t_shirts;  -- expect 80
SELECT COUNT(*) AS total_discounts FROM discounts; -- expect 10
