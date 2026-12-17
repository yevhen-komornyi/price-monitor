import argparse
import csv
import logging
import sqlite3

from database import (
    add_product,
    get_latest_price,
    get_price_history,
    get_product_id,
    init_db,
    save_price,
)
from price_utils import calculate_price_change
from scraper import fetch_page, parse_price

logger = logging.getLogger(__name__)

def parse_arguments():
    parser = argparse.ArgumentParser(description="Price monitoring CLI")
    parser.add_argument("command", choices=["check", "list", "history"])
    parser.add_argument("product_id", nargs="?", type=int, help="Product ID (positive integer).")
    args = parser.parse_args()
    return args


def list_products():
    try:
        products = load_products("products.csv")
        if not products:
            print("No products found.")

        for index, product in enumerate(products, start=1):
            print(f'{index}. {product["name"]} — {product["url"]}')

    except FileNotFoundError:
        print("Products file not found")
    except KeyError:
        print("Invalid CSV format.")


def show_history(product_id):
    history = get_price_history(product_id)
    if not history:
        print("No price history found.")
        return
    for price, checked_at in history:
        print(f"{checked_at} - £{price:.2f}")


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.FileHandler("price_monitor.log", encoding="utf-8"), logging.StreamHandler()]
    )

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
    logger.info("PriceMonitor started")
    init_db()
    try:
        products = load_products('products.csv')
    except FileNotFoundError as exc:
        logger.error("Failed to load products: %s", exc)
        return 

    for product in products:
        html = fetch_page(product['url'])
        
        if html is None:
            logger.warning("Page unavailable: %s (%s)", product['name'], product['url'])
            print(f"Page unavailable: {product['name']} ({product['url']})")
            continue
        
        price = parse_price(html)

        if price is None:
            logger.warning("Price unavailable: %s", product['name'])
            print(f"Price unavailable: {product['name']}")
            continue

        add_product(product['name'], product['url'])
        product_id = get_product_id(product['url'])

        if product_id is None:
            logger.warning("Product ID not found: %s", product['name'])
            print(f"Product ID not found: {product['name']}")
            continue

        previous_price = get_latest_price(product_id)
        if previous_price is None:
            print(f'First price recorded: {product["name"]} - £{price:.2f}')
        else:
            percent = calculate_price_change(previous_price, price)

            if  price < previous_price:
                print(f'Price dropped: {product["name"]} - £{previous_price:.2f} → £{price:.2f} ({percent:.2f}%)')
            
            elif price > previous_price:
                if percent is None:
                    print(f'Price increased: {product["name"]} - £{previous_price:.2f} → £{price:.2f}')
                else:
                    print(f'Price increased: {product["name"]} - £{previous_price:.2f} → £{price:.2f} ({percent:.2f}%)')

            else:
                print(f'Price unchanged: {product["name"]} - £{price:.2f}')

        try:
            save_price(product_id, price)
        except sqlite3.OperationalError as exc:
            logger.error("Failed to save price for %s: %s", product["name"], exc)
            continue
        
        print(f'Price saved: {product["name"]} - £{price:.2f}')


if __name__ == "__main__":
    setup_logging()
    args = parse_arguments()
    if args.command == "check":
        main()

    elif args.command == "list":
        list_products()

    elif args.command == "history":
        if args.product_id is None:
            print("Product ID is required.")
        elif args.product_id < 1:
            print("Product ID must be a positive integer.")
        else:
            show_history(args.product_id)
            