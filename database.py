from contextlib import closing
import sqlite3

DB_PATH = "market.db"

def _get_connection() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    with closing(_get_connection()) as con:
        with con:
            cur = con.cursor()

            cur.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    title TEXT PRIMARY KEY,
                    category TEXT,
                    last_updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active INTEGER DEFAULT 1
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS offers (
                    title TEXT,
                    price_cents INTEGER,
                    amount INTEGER,
                    PRIMARY KEY (title, price_cents),
                    FOREIGN KEY (title) REFERENCES items (title) ON DELETE CASCADE
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    title TEXT,
                    price_cents INTEGER,
                    amount INTEGER,
                    PRIMARY KEY (title, price_cents),
                    FOREIGN KEY (title) REFERENCES items (title) ON DELETE CASCADE
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    sale_date INTEGER,
                    price_cents INTEGER,
                    is_order INTEGER,
                    FOREIGN KEY (title) REFERENCES items (title) ON DELETE CASCADE
                )
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_history_title_date
                ON history (title, sale_date)
            """)

def add_items(items_list: list[tuple[str, str]]) -> None:
    with closing(_get_connection()) as con:
        with con:
            cur = con.cursor()

            cur.executemany("""
            INSERT INTO items (title, category, last_updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(title) DO UPDATE SET
                last_updated_at = CURRENT_TIMESTAMP
            """, items_list)

def touch_item_timestamp(title: str) -> None:
    with closing(_get_connection()) as con:
        with con:
            cur = con.cursor()

            cur.execute("""
            UPDATE items SET last_updated_at = CURRENT_TIMESTAMP WHERE title = ?
            """, [title])

            if cur.rowcount == 0:
                raise ValueError(f"Item '{title}' does not exist in the database.")

def get_items_titles(category: str = "", active: bool = True) -> list[str]:
    with closing(_get_connection()) as con:
        cur = con.cursor()

        query = "SELECT title FROM items WHERE is_active = ?"
        params: list[int | str] = [1 if active else 0]

        if category:
            query += " AND category = ?"
            params.append(category)

        cur.execute(query, params)
        return [row[0] for row in cur.fetchall()]

def update_offers(title: str, offers: dict[int, int]) -> None:
    with closing(_get_connection()) as con:
        with con:
            cur = con.cursor()

            cur.execute("DELETE FROM offers WHERE title = ?", [title])

            db_data = [(title, price, amount) for price, amount in offers.items()]

            if db_data:
                cur.executemany("""
                    INSERT INTO offers (title, price_cents, amount) 
                    VALUES (?, ?, ?)
                """, db_data
                )

def update_orders(title: str, orders: dict[int, int]) -> None:
    with closing(_get_connection()) as con:
        with con:
            cur = con.cursor()

            cur.execute("DELETE FROM orders WHERE title = ?", [title])

            db_data = [(title, price, amount) for price, amount in orders.items()]

            if db_data:
                cur.executemany("""
                    INSERT INTO orders (title, price_cents, amount) 
                    VALUES (?, ?, ?)
                """, db_data
                )

def update_sales(title: str, sales: list[tuple[int, int, int]]) -> None:
    if not sales:
        return

    with closing(_get_connection()) as con:
        with con:
            cur = con.cursor()

            db_data = [(title, sale_date, price, is_order) for sale_date, price, is_order in sales]

            cur.executemany("""
                INSERT INTO history (title, sale_date, price_cents, is_order) 
                VALUES (?, ?, ?, ?)
            """, db_data
            )

def get_last_sale_date(title: str) -> int | None:
    with closing(_get_connection()) as con:
        cur = con.cursor()
        cur.execute("SELECT MAX(sale_date) FROM history WHERE title = ?", [title])
        res = cur.fetchone()
        return res[0] if res else None
