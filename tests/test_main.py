import sqlite3
from unittest.mock import call, patch

from main import load_products, main


def test_sample_products(sample_products):
    assert len(sample_products) == 1
    assert sample_products[0]["name"] == "Test Book"
    assert sample_products[0]["url"] == "https://example.com/book"


def test_load_products(tmp_path):
    file_path = tmp_path / "example.txt"
    csv_content = "name,url\nTest Book,https://example.com/book\n"
    file_path.write_text(csv_content, encoding="utf-8")
    result = load_products(file_path)
    assert result == [{'name': 'Test Book', 'url': 'https://example.com/book'}]


def test_load_products_duplicate_urls(tmp_path):
    file_path = tmp_path / "products.csv"
    csv_content = "name,url\nTest Book,https://example.com/book\nTest Book 2,https://example.com/book\nTest Book 3,https://example.com/book-3\n"
    file_path.write_text(csv_content, encoding="utf-8")
    result = load_products(file_path)
    assert result == [
        {'name': 'Test Book', 'url': 'https://example.com/book'}, 
        {'name': 'Test Book 3', 'url': 'https://example.com/book-3'}
        ]


def test_load_products_skips_empty_fields(tmp_path):
    file_path = tmp_path / "products.csv"
    csv_content = (
        "name,url\n"
        "First Book,https://example.com/book-1\n"
        ",https://example.com/book-2\n"
        "Third Book,\n"
        "Fourth Book,https://example.com/book-4\n"
    )
    file_path.write_text(csv_content, encoding="utf-8")
    result = load_products(file_path)
    assert result == [
        {'name': 'First Book', 'url': 'https://example.com/book-1'}, 
        {'name': 'Fourth Book', 'url': 'https://example.com/book-4'}
    ]


def test_load_products_strips_whitespace(tmp_path):
    file_path = tmp_path / "products.csv"
    csv_content = (
        "name,url\n"
        "   Python Book   ,   https://example.com/python\n"
    )
    file_path.write_text(csv_content, encoding="utf-8")
    result = load_products(file_path)
    assert result == [{'name': 'Python Book', 'url': 'https://example.com/python'}]


def test_load_products_empty_csv(tmp_path):
    file_path = tmp_path / "products.csv"
    csv_content = "name,url\n"
    file_path.write_text(csv_content, encoding="utf-8")
    result = load_products(file_path)
    assert result == []


def test_main_unavailable():
    with (
        patch("main.load_products", return_value=[{"name":"Test Book", "url":"https://example.com/book"}]),
        patch("main.fetch_page", return_value=None) as mock_fetch,
        patch("main.parse_price") as mock_parse,
        patch("main.save_price") as mock_save,
        patch("main.init_db")
    ):
        main()
        mock_fetch.assert_called_once_with("https://example.com/book")
        mock_parse.assert_not_called()
        mock_save.assert_not_called()


def test_main_price_unavailable():
    with (
        patch("main.load_products", return_value=[{"name":"Test Book", "url":"https://example.com/book"}]),
        patch("main.fetch_page", return_value="<html></html>") as mock_fetch,
        patch("main.parse_price", return_value=None) as mock_parse,
        patch("main.save_price") as mock_save,
        patch("main.init_db")
    ):
        main()
        mock_fetch.assert_called_once_with("https://example.com/book")
        mock_parse.assert_called_once_with("<html></html>")
        mock_save.assert_not_called()


def test_main_first_price():
    with (
        patch("main.load_products", return_value=[{"name":"Test Book", "url":"https://example.com/book"}]),
        patch("main.fetch_page", return_value="<html></html>"),
        patch("main.parse_price", return_value=51.77),
        patch("main.init_db"),
        patch("main.add_product") as mock_product,
        patch("main.get_product_id", return_value=1),
        patch("main.get_latest_price", return_value=None),
        patch("main.save_price") as mock_save,
    ):
        main()
        mock_product.assert_called_once_with("Test Book", "https://example.com/book")
        mock_save.assert_called_once_with(1, 51.77)

def test_main_price_drop(capsys, sample_products, mock_price_dependencies):
    with (
        patch("main.load_products", return_value=sample_products),
        patch("main.init_db"),
        patch("main.add_product") as mock_product,
        patch("main.get_product_id", return_value=1),
        patch("main.save_price") as mock_save,
    ):
        mock_price_dependencies["parse_price"].return_value = 80.0
        mock_price_dependencies["get_latest_price"].return_value = 100.0
        main()
        captured = capsys.readouterr()
        mock_price_dependencies["fetch_page"].assert_called_once_with(sample_products[0]["url"])
        mock_price_dependencies["parse_price"].assert_called_once_with(mock_price_dependencies["fetch_page"].return_value)
        mock_product.assert_called_once_with(sample_products[0]["name"], sample_products[0]["url"])
        mock_price_dependencies["get_latest_price"].assert_called_once_with(1)
        mock_save.assert_called_once_with(1, 80.0)
        assert "Price dropped:" in captured.out
        assert "(-20.00%)" in captured.out


def test_main_price_increase(capsys, sample_products, mock_price_dependencies):
    with (
        patch("main.load_products", return_value=sample_products),
        patch("main.init_db"),
        patch("main.add_product") as mock_product,
        patch("main.get_product_id", return_value=1),
        patch("main.save_price") as mock_save,
    ):
        mock_price_dependencies["parse_price"].return_value = 100.0
        mock_price_dependencies["get_latest_price"].return_value = 80.0
        main()
        captured = capsys.readouterr()
        mock_price_dependencies["fetch_page"].assert_called_once_with(sample_products[0]["url"])
        mock_price_dependencies["parse_price"].assert_called_once_with(mock_price_dependencies["fetch_page"].return_value)
        mock_product.assert_called_once_with(sample_products[0]["name"], sample_products[0]["url"])
        mock_price_dependencies["get_latest_price"].assert_called_once_with(1)
        mock_save.assert_called_once_with(1, 100.0)
        assert "Price increased:" in captured.out
        assert "(25.00%)" in captured.out


def test_main_price_unchanged(capsys, sample_products, mock_price_dependencies):
    with (
        patch("main.load_products", return_value=sample_products),
        patch("main.init_db"),
        patch("main.add_product") as mock_product,
        patch("main.get_product_id", return_value=1),
        patch("main.save_price") as mock_save,
    ):
        main()
        captured = capsys.readouterr()
        mock_price_dependencies["fetch_page"].assert_called_once_with("https://example.com/book")
        mock_price_dependencies["parse_price"].assert_called_once_with(mock_price_dependencies["fetch_page"].return_value)
        mock_product.assert_called_once_with("Test Book", "https://example.com/book")
        mock_price_dependencies["get_latest_price"].assert_called_once_with(1)
        mock_save.assert_called_once_with(1, 75.0)
        assert "Price unchanged: Test Book - £75.00" in captured.out
        assert "Price saved:" in captured.out


def test_main_product_id_not_found(capsys, sample_products, mock_price_dependencies):
    with (
        patch("main.load_products", return_value=sample_products),
        patch("main.init_db"),
        patch("main.add_product") as mock_product,
        patch("main.get_product_id", return_value=None) as mock_get_product_id,
        patch("main.save_price") as mock_save,
    ):
        main()
        captured = capsys.readouterr()
        mock_price_dependencies["fetch_page"].assert_called_once_with(sample_products[0]["url"])
        mock_price_dependencies["parse_price"].assert_called_once_with(mock_price_dependencies["fetch_page"].return_value)
        mock_product.assert_called_once_with(sample_products[0]["name"], sample_products[0]["url"])
        mock_get_product_id.assert_called_once_with(sample_products[0]["url"])
        mock_price_dependencies["get_latest_price"].assert_not_called()
        mock_save.assert_not_called()
        assert "Product ID not found: Test Book" in captured.out
        

def test_main_handles_missing_products_file(mock_price_dependencies):
    error = FileNotFoundError("products.csv")
    with (
        patch("main.load_products", side_effect=error),
        patch("main.logger.error") as mock_logger_error
    ):
        main()
        mock_price_dependencies["fetch_page"].assert_not_called()
        mock_logger_error.assert_called_once_with("Failed to load products: %s", error)


def test_main_handles_database_error(capsys, sample_products, mock_price_dependencies):
    error = sqlite3.OperationalError("database is locked")
    with (
        patch("main.load_products", return_value=sample_products),
        patch("main.init_db"),
        patch("main.add_product") as mock_product,
        patch("main.get_product_id", return_value=1) as mock_get_product_id,
        patch("main.logger.error") as mock_logger_error,
        patch("main.save_price", side_effect=error) as mock_save
    ):
        main()
        mock_price_dependencies["fetch_page"].assert_called_once_with(sample_products[0]["url"])
        mock_price_dependencies["parse_price"].assert_called_once_with(mock_price_dependencies["fetch_page"].return_value)
        mock_product.assert_called_once_with(sample_products[0]["name"], sample_products[0]["url"])
        mock_get_product_id.assert_called_once_with(sample_products[0]["url"])
        mock_price_dependencies["get_latest_price"].assert_called_once_with(1)
        mock_save.assert_called_once_with(1, 75.0)
        mock_logger_error.assert_called_once_with("Failed to save price for %s: %s", sample_products[0]["name"], error)
        captured = capsys.readouterr()
        assert "Price saved" not in captured.out


def test_main_continues_after_database_error(capsys, mock_price_dependencies):
    sample_products = [
        {"name": "Book A", "url": "https://example.com/a"},
        {"name": "Book B", "url": "https://example.com/b"},
        {"name": "Book C", "url": "https://example.com/c"},
    ]
    with(
        patch("main.load_products", return_value=sample_products),
        patch("main.init_db"),
        patch("main.add_product"),
        patch("main.get_product_id") as mock_get_product_id,
        patch("main.save_price") as mock_save,
        patch("main.logger.error") as mock_logger_error,
    ):
        mock_get_product_id.side_effect = [1, 2, 3]
        error = sqlite3.OperationalError("database is locked")
        mock_save.side_effect = [None, error, None]
        main()
        mock_logger_error.assert_called_once_with(
            "Failed to save price for %s: %s",
            "Book B",
            error
        )
        captured = capsys.readouterr()
        assert "Price saved: Book A" in captured.out
        assert "Price saved: Book B" not in captured.out
        assert "Price saved: Book C" in captured.out
        assert mock_save.call_args_list == [
            call(1, 75.0),
            call(2, 75.0),
            call(3, 75.0),
        ]