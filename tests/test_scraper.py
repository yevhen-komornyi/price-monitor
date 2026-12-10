from scraper import parse_price

def test_parse_valid_price():
    html = '<p class="price_color">£51.77</p>'
    actual_result = parse_price(html)
    expected_result = 51.77
    assert actual_result == expected_result