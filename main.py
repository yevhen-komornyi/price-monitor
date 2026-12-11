import csv

from scraper import fetch_page, parse_price

from database import init_db, add_product, get_product_id, save_price, get_latest_price
from price_utils import calculate_price_change

def load_products(path):
    with open(path, mode='r', encoding='utf-8', newline='') as file:
        reader = csv.DictReader(file)
        products = []
        seen_urls = set()
        for row in reader:
            name = (row['name'] or '').strip()
            url = (row['url'] or '').strip()
        
            if name and url and url not in seen_urls:
                products.append({'name':name, 'url':url})
                seen_urls.add(url)
        return products

def main():
    init_db()
    products = load_products('products.csv')
    for product in products:
        html = fetch_page(product['url'])
        
        if html is None:
            print(f"Page unavailable: {product['name']} ({product['url']})")
            continue
        
        price = parse_price(html)

        if price is None:
            print(f"Price unavailable: {product['name']}")
            continue

        add_product(product['name'], product['url'])
        product_id = get_product_id(product['url'])

        if product_id is None:
            print(f"Product ID not found: {product['name']}")
            continue

        previous_price = get_latest_price(product_id)
        if previous_price is None:
            percent = None
        else:
            percent = calculate_price_change(previous_price, price)

        if previous_price is None:
            print(f'First price recorded: {product["name"]} - £{price:.2f}')

        elif  price < previous_price:
            print(f'Price dropped: {product["name"]} - £{previous_price:.2f} → £{price:.2f} ({percent:.2f}%)')
        
        elif price > previous_price:
            if percent is None:
                print(f'Price increased: {product["name"]} - £{previous_price:.2f} → £{price:.2f}')
            else:
                print(f'Price increased: {product["name"]} - £{previous_price:.2f} → £{price:.2f} ({percent:.2f}%)')

        else:
            print(f'Price unchanged: {product["name"]} - £{price:.2f}')
        
        save_price(product_id, price)
        print(f'Price saved: {product["name"]} - £{price:.2f}')

if __name__ == "__main__":
    main()