import sqlite3

from database import (
    add_product,
    get_latest_price,
    get_price_history,
    get_product_id,
    init_db,
    save_price,
)


def test_database_path(tmp_path):
    db_path = tmp_path / "test_prices.db"
    assert db_path.name == "test_prices.db"
    assert not db_path.exists()


def test_init_db(tmp_path, monkeypatch):
    db_path = tmp_path / "prices.db"
    monkeypatch.chdir(tmp_path)
    init_db()
    assert db_path.exists()


def test_init_db_creates_tables(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    conn = sqlite3.connect("prices.db")
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )
    table_names = {row[0] for row in cur.fetchall()}
    conn.close()
    assert "products" in table_names
    assert "price_history" in table_names


def test_add_product(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    name = "Test Book"
    url = "https://example.com/book"
    add_product(name, url)
    conn = sqlite3.connect("prices.db")
    cur = conn.cursor()
    cur.execute("SELECT name, url FROM products WHERE url = ?", (url,))
    result = cur.fetchone()
    conn.close()
    assert result == ("Test Book", "https://example.com/book")


def test_add_duplicate_product(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    name = "Test Book"
    url = "https://example.com/book"
    add_product(name, url)
    add_product(name, url)
    conn = sqlite3.connect("prices.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM products")
    result = cur.fetchone()
    conn.close()
    assert result == (1,)


def test_duplicate_product_keeps_original_name(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    original_name = "First Book"
    duplicate_name = "Second Book"
    url = "https://example.com/book"
    add_product(original_name, url)
    add_product(duplicate_name, url)
    conn = sqlite3.connect("prices.db")
    cur = conn.cursor()
    cur.execute("SELECT name FROM products WHERE url = ?", (url,))
    result = cur.fetchone()
    conn.close()
    assert result[0] == "First Book"


def test_get_product_id(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    name = "Test Book"
    url = "https://example.com/book"
    add_product(name, url)
    product_id = get_product_id(url)
    conn = sqlite3.connect("prices.db")
    cur = conn.cursor()
    cur.execute("SELECT id FROM products WHERE url = ?", (url,))
    result = cur.fetchone()
    conn.close()
    assert result[0] == product_id


def test_get_product_id_not_found(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    result = get_product_id("https://example.com/missing")
    assert result is None


def test_save_price(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    name = "Test Book"
    url = "https://example.com/book"
    add_product(name, url)
    product_id = get_product_id(url)
    save_price(product_id, 49.99)
    conn = sqlite3.connect("prices.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT product_id, price 
        FROM price_history
        WHERE product_id = ?
    """, (product_id,))
    result = cur.fetchone()
    conn.close()
    assert result == (product_id, 49.99)


def test_save_multiple_prices(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    name = "Test Book"
    url = "https://example.com/book"
    add_product(name, url)
    product_id = get_product_id(url)
    save_price(product_id, 49.99)
    save_price(product_id, 39.99)
    save_price(product_id, 44.99)
    conn = sqlite3.connect("prices.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT price
        FROM price_history
        WHERE product_id = ?
        ORDER BY id ASC
    """, (product_id,))
    result = cur.fetchall()
    conn.close()
    assert result == [(49.99,), (39.99,), (44.99,)]


def test_get_latest_price(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    name = "Test Book"
    url = "https://example.com/book"
    add_product(name, url)
    product_id = get_product_id(url)
    save_price(product_id, 49.99)
    save_price(product_id, 39.99)
    save_price(product_id, 44.99)
    result = get_latest_price(product_id)
    assert result == 44.99


def test_get_latest_price_no_history(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    name = "Test Book"
    url = "https://example.com/book"
    add_product(name, url)
    product_id = get_product_id(url)
    result = get_latest_price(product_id)
    assert result is None


def test_get_latest_price_for_different_products(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    add_product("First Book", "https://example.com/book-1")
    add_product("Second Book", "https://example.com/book-2")
    first_book_id = get_product_id("https://example.com/book-1")
    second_book_id = get_product_id("https://example.com/book-2")
    save_price(first_book_id, 50.0)
    save_price(first_book_id, 40.0)
    save_price(second_book_id, 100.0)
    save_price(second_book_id, 90.0)
    latest_price_first_book = get_latest_price(first_book_id)
    latest_price_second_book = get_latest_price(second_book_id)
    assert latest_price_first_book == 40.0
    assert latest_price_second_book == 90.0


def test_get_price_history_returns_latest_records(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    db_path = tmp_path / "prices.db"
    init_db()
    add_product("First Book", "https://example.com/book-1")
    product_id = get_product_id("https://example.com/book-1")
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        data = [
            (product_id, 100.0, "2026-12-10 12:00:00"),
            (product_id, 90.0, "2026-12-11 12:00:00"),
            (product_id, 80.0, "2026-12-12 12:00:00")
        ]
        cur.executemany("""
            INSERT INTO price_history(product_id, price, checked_at)
            VALUES (?, ?, ?)
        """, data)
        conn.commit()
    finally:
        conn.close()
    history = get_price_history(product_id, limit=2)
    assert history == [
        (80.0, "2026-12-12 12:00:00"),
        (90.0, "2026-12-11 12:00:00"),
    ]


def test_get_price_history_returns_empty_list(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    init_db()
    add_product("First Book", "https://example.com/book-1")
    product_id = get_product_id("https://example.com/book-1")
    
    assert get_price_history(product_id) == []


def test_get_price_history_orders_same_timestamp_by_id(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    init_db()
    add_product("Test Book", "https://example.com/book-1")
    product_id = get_product_id("https://example.com/book-1")
    conn = sqlite3.connect("prices.db")
    try:
        cur = conn.cursor()
        data = [
            (product_id, 100.0, "2026-12-15 12:00:00"),
            (product_id, 90.0, "2026-12-15 12:00:00"),
            (product_id, 80.0, "2026-12-15 12:00:00")
        ]
        cur.executemany("""
            INSERT INTO price_history(product_id, price, checked_at)
            VALUES (?, ?, ?)
        """, data)
        conn.commit()
    finally:
        conn.close()

    result = get_price_history(product_id)

    assert result == [
        (80.0, "2026-12-15 12:00:00"),
        (90.0, "2026-12-15 12:00:00"),
        (100.0, "2026-12-15 12:00:00"),
    ]