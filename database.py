import sqlite3
from datetime import datetime


def init_db():
    conn = sqlite3.connect('prices.db')
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                url TEXT NOT NULL UNIQUE
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS price_history(
                id INTEGER PRIMARY KEY,
                product_id INTEGER NOT NULL,
                price REAL NOT NULL,
                checked_at DATETIME NOT NULL,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        """)
        conn.commit()
    finally:
        conn.close()

def add_product(name, url):
    conn = sqlite3.connect('prices.db')
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        cur = conn.cursor()
        cur.execute("INSERT OR IGNORE INTO products (name, url) VALUES (?, ?)", (name, url))
        conn.commit()
    finally:
        conn.close()

def get_product_id(url):
    conn = sqlite3.connect('prices.db')
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT products.id
            FROM products
            WHERE url = ?
        """,
        (url,)
        )
        result = cur.fetchone()
        if result is None:
            return None
    finally:
        conn.close()
    return result[0]

def save_price(product_id, price):
    conn = sqlite3.connect('prices.db')
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        cur = conn.cursor()
        checked_at = datetime.now().isoformat(sep=" ", timespec="seconds")
        cur.execute("""
            INSERT INTO price_history (product_id, price, checked_at)
            VALUES (?, ?, ?)
        """,
        (product_id, price, checked_at)
        )
        conn.commit()    
    finally:
        conn.close()

def get_latest_price(product_id):
    conn = sqlite3.connect('prices.db')
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT price
            FROM price_history
            WHERE product_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, 
        (product_id,)
        )
        result = cur.fetchone()
    finally:
        conn.close()
    if result is None:
        return None
    return result[0]


def get_price_history(product_id, limit=10):
    conn = sqlite3.connect('prices.db')
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT price, checked_at
            FROM price_history
            WHERE product_id = ?
            ORDER BY checked_at DESC, id DESC
            LIMIT ?
        """, 
        (product_id, limit)
        )
        result = cur.fetchall()
    finally:
        conn.close()
    return result
