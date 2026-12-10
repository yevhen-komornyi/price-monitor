import pytest

from price_utils import calculate_price_change


def test_price_drop():
    previous_price = 100
    current_price = 80
    actual_result = calculate_price_change(previous_price, current_price)
    expected_result = -20.0
    assert actual_result == expected_result


def test_price_increase():
    previous_price = 100
    current_price = 120
    actual_result = calculate_price_change(previous_price, current_price)
    expected_result = 20.0
    assert actual_result == expected_result


def test_price_unchanged():
    previous_price = 100
    current_price = 100
    actual_result = calculate_price_change(previous_price, current_price)
    expected_result = 0.0
    assert actual_result == expected_result


def test_previous_price_zero():
    previous_price = 0
    current_price = 50
    actual_result = calculate_price_change(previous_price, current_price)
    assert actual_result is None


@pytest.mark.parametrize(
    "previous_price, current_price, expected",
    [
        (100, 80, -20.0),
        (100, 120, 20.0),
        (100, 100, 0.0),
        (0, 50, None),
    ]
)
def test_price_change_parametrized(previous_price, current_price, expected):
    assert calculate_price_change(previous_price, current_price) == expected

