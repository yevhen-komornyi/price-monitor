# PriceMonitor

A Python command-line application for monitoring product prices on websites.

PriceMonitor extracts product prices from web pages, stores price history in an SQLite database, and detects price increases or decreases between checks.

The project demonstrates practical Python skills in web scraping, database management, command-line interfaces, logging, error handling, and automated testing.

## Features

- **Web scraping:** Fetches HTML pages using Requests and extracts prices with BeautifulSoup.
- **Price tracking:** Detects price increases, decreases, and unchanged prices.
- **Price history:** Stores product prices and timestamps in SQLite.
- **CSV configuration:** Loads product names and URLs from a CSV file.
- **Duplicate filtering:** Ignores duplicate product URLs in the CSV input.
- **Command-line interface:** Supports checking prices, listing products, and viewing price history.
- **Error handling:** Handles network failures, missing prices, invalid price values, and selected database errors.
- **Logging:** Records application events and errors in a log file.
- **Automated tests:** Uses pytest to test application functionality.

## Technologies

- Python 3
- Requests
- BeautifulSoup4
- SQLite3
- pytest
- argparse
- CSV
- logging

## Project Structure

```text
price-monitor/
├── tests/               # Automated tests
├── .gitignore           # Git ignore rules
├── database.py          # SQLite database operations
├── main.py              # CLI and application logic
├── price_utils.py       # Price change calculations
├── products.csv         # Product configuration
├── README.md            # Project documentation
├── requirements.txt     # Python dependencies
└── scraper.py           # HTTP requests and price parsing
```

Local runtime files, such as the SQLite database, application logs, and virtual environment, are excluded from version control.

## Installation

**1. Clone the repository**

```bash
git clone https://github.com/yevhen-komornyi/price-monitor
cd price-monitor
```

**2. Create a virtual environment**

```bash
python -m venv .venv
```

**3. Activate the virtual environment**

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

**4. Install dependencies**

```bash
python -m pip install -r requirements.txt
```

## Configuration

The `products.csv` file contains example products for demonstration purposes. You can edit this file to add or remove products.

Example:

```csv
name,url
Book One,https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html
Book Two,https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html
```

Each row must contain a product name and its URL.

**Important:** The current scraper is designed for pages that use the HTML element:

```html
<p class="price_color">£51.77</p>
```

It is compatible with the price markup used by [Books to Scrape](https://books.toscrape.com/). Other websites may require changes to the HTML selector or parsing logic.

## Usage

### Check product prices

```bash
python main.py check
```

Fetches product pages, extracts current prices, compares them with previously recorded prices, and saves new price records.

Example output:

```text
First price recorded: Book One - £51.77
Price saved: Book One - £51.77
```

On subsequent checks, the application reports price changes when detected.

### List configured products

```bash
python main.py list
```

Displays the products configured in `products.csv`, including their names and URLs.

### View price history

```bash
python main.py history 1
```

Displays the latest recorded prices for the product with database ID `1`.

The ID refers to the product stored in SQLite, not its position in the CSV file.

### Display CLI help

```bash
python main.py --help
```

Shows the available commands and arguments.

## How It Works

1. Reads product names and URLs from `products.csv`.
2. Sends HTTP requests to the configured product pages.
3. Extracts and validates the product prices.
4. Registers products in the SQLite database.
5. Retrieves the previously recorded price for each product.
6. Calculates the percentage change when applicable.
7. Displays the price comparison result.
8. Saves the latest price and timestamp in the database.

## Price Validation

The application rejects:

- Missing price elements.
- Invalid price strings.
- Negative prices.
- `NaN` values.
- Infinite values.

A price of zero is accepted. When the previous price is zero, percentage change is not calculated to avoid division by zero.

## Testing

The project uses pytest for automated testing.

Run the test suite from the project root:

```bash
python -m pytest -q
```

## Logging

PriceMonitor uses Python's built-in logging module.

Application events and errors are written to:

```text
price_monitor.log
```

Log messages are also displayed in the terminal.

## Limitations

- The current HTML parser targets a specific price element (`p.price_color`).
- JavaScript-rendered prices are not supported by the current Requests-based scraper.
- Prices are parsed as floating-point numbers; a decimal-based representation would be preferable for more demanding financial applications.
- Price checks run manually through the CLI; automatic scheduling is not included.


## Author

Yevhen Komornyi · Python automation and scripting

GitHub: https://github.com/yevhen-komornyi