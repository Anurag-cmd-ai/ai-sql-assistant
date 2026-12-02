"""
build_sqlite_db.py - creates mystore.db (the SQLite version of the t-shirt sample).
Run once:  python build_sqlite_db.py
Then commit mystore.db to GitHub together with the code.
"""

import random
import sqlite3
from itertools import product
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent / "mystore.db"

SCHEMA = """
CREATE TABLE t_shirts (
    t_shirt_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    brand          TEXT NOT NULL CHECK (brand IN ('Van Heusen', 'Levi', 'Nike', 'Adidas')),
    color          TEXT NOT NULL CHECK (color IN ('Red', 'Blue', 'Black', 'White')),
    size           TEXT NOT NULL CHECK (size IN ('XS', 'S', 'M', 'L', 'XL')),
    price          INTEGER CHECK (price BETWEEN 10 AND 50),
    stock_quantity INTEGER NOT NULL,
    UNIQUE (brand, color, size)
);

CREATE TABLE discounts (
    discount_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    t_shirt_id   INTEGER NOT NULL REFERENCES t_shirts(t_shirt_id),
    pct_discount REAL CHECK (pct_discount BETWEEN 0 AND 100)
);
"""

BRANDS = ["Van Heusen", "Levi", "Nike", "Adidas"]
COLORS = ["Red", "Blue", "Black", "White"]
SIZES = ["XS", "S", "M", "L", "XL"]


def main():
    random.seed(42)  # same data every time you rebuild
    if DB_FILE.exists():
        DB_FILE.unlink()

    conn = sqlite3.connect(DB_FILE)
    conn.executescript(SCHEMA)

    # 4 brands x 4 colors x 5 sizes = 80 rows, random price 10-50 and stock 10-100
    rows = [
        (brand, color, size, random.randint(10, 50), random.randint(10, 100))
        for brand, color, size in product(BRANDS, COLORS, SIZES)
    ]
    conn.executemany(
        "INSERT INTO t_shirts (brand, color, size, price, stock_quantity) VALUES (?, ?, ?, ?, ?)",
        rows,
    )

    # Discounts (5% to 45%) for the first 10 t-shirts
    conn.execute(
        """
        INSERT INTO discounts (t_shirt_id, pct_discount)
        SELECT t_shirt_id, 5 + 5 * (t_shirt_id % 9)
        FROM t_shirts ORDER BY t_shirt_id LIMIT 10
        """
    )
    conn.commit()

    print("t_shirts:  ", conn.execute("SELECT COUNT(*) FROM t_shirts").fetchone()[0])
    print("discounts: ", conn.execute("SELECT COUNT(*) FROM discounts").fetchone()[0])
    conn.close()
    print(f"Created {DB_FILE.name}")


if __name__ == "__main__":
    main()
