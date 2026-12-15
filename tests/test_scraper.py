from unittest.mock import Mock, patch

import requests

from scraper import fetch_page, parse_price


def test_parse_valid_price():
    html = '<p class="price_color">£51.77</p>'
    actual_result = parse_price(html)
    expected_result = 51.77
    assert actual_result == expected_result


def test_parse_missing_price():
    html = '<div class="product">Book</div>'
    actual_result = parse_price(html)
    assert actual_result is None


def test_parse_invalid_price():
    html = '<p class="price_color">£invalid</p>'
    actual_result = parse_price(html)
    assert actual_result is None


def test_fetch_page_success():
    fake_response = Mock()
    fake_response.text = "<html>Test page</html>"
    with patch("scraper.requests.get") as mock_get:
        mock_get.return_value = fake_response
        actual_result = fetch_page("https://example.com")
    expected_result = "<html>Test page</html>"
    assert actual_result == expected_result


def test_fetch_page_connection_error():
    with patch("scraper.requests.get") as mock_get:
        mock_get.side_effect = requests.exceptions.ConnectionError
        actual_result = fetch_page("https://example.com")
    assert actual_result is None


def test_fetch_page_http_error():
    fake_response = Mock()
    fake_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Not Found")
    with patch("scraper.requests.get") as mock_get:
        mock_get.return_value = fake_response
        actual_result = fetch_page("https://example.com/missing")
    assert actual_result is None