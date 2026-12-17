import math

import requests
from bs4 import BeautifulSoup


def fetch_page(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'
    except requests.RequestException as e:
        print(f'Error:{e}')
        return None
    return response.text


def parse_price(html):
    soup = BeautifulSoup(html, 'html.parser')
    price_element = soup.find("p", class_="price_color")
    if price_element is None:
        return None
    try:
        price_text = price_element.text
        price = float(price_text.replace("£", "").strip())
        if price < 0 or not math.isfinite(price):
            return None
    except ValueError:
        return None
    return price


