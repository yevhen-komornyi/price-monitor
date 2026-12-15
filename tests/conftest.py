from unittest.mock import DEFAULT, patch

import pytest


@pytest.fixture
def sample_products():
    return [
        {"name": "Test Book", "url": "https://example.com/book"}
    ]


@pytest.fixture
def mock_price_dependencies():
    with patch.multiple(
        "main",
        fetch_page = DEFAULT,
        parse_price = DEFAULT,
        get_latest_price = DEFAULT
    ) as mocks:
        mocks["fetch_page"].return_value = "<html></html>"
        mocks["parse_price"].return_value = 75.0
        mocks["get_latest_price"].return_value = 75.0
        yield mocks