"""Scrape product listings from books.toscrape.com (a site built for scraping practice) into CSV and Excel.

Usage:  python scrape_books.py [--pages N] [--details]
  --pages N    number of catalogue pages to scrape (default: all 50)
  --details    also open each product page for stock count and UPC (slower)
"""
import argparse
import csv
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://books.toscrape.com/catalogue/"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
HEADERS = {"User-Agent": "Mozilla/5.0 (demo scraper; contact: you@example.com)"}
DELAY_SECONDS = 0.5  # be polite: never hammer a site


def get_soup(session, url):
    for attempt in range(3):
        try:
            response = session.get(url, headers=HEADERS, timeout=15)
            response.raise_for_status()
            response.encoding = "utf-8"
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as error:
            print(f"  retry {attempt + 1}/3 for {url}: {error}")
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Could not fetch {url}")


def parse_listing(card, page_url):
    link = card.h3.a
    return {
        "title": link["title"],
        "price_gbp": float(card.select_one(".price_color").text.strip().lstrip("£")),
        "rating": RATINGS.get(card.select_one(".star-rating")["class"][1], 0),
        "in_stock": "In stock" in card.select_one(".availability").text,
        "url": urljoin(page_url, link["href"]),
    }


def add_details(session, book):
    soup = get_soup(session, book["url"])
    table = {row.th.text: row.td.text for row in soup.select("table.table tr")}
    book["upc"] = table.get("UPC", "")
    book["stock_count"] = int("".join(ch for ch in table.get("Availability", "") if ch.isdigit()) or 0)
    book["category"] = soup.select("ul.breadcrumb li a")[-1].text


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=int, default=50)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--out", default="books")
    args = parser.parse_args()

    session = requests.Session()
    books = []
    url = urljoin(BASE, "page-1.html")
    for page in range(1, args.pages + 1):
        soup = get_soup(session, url)
        cards = soup.select("article.product_pod")
        page_books = [parse_listing(card, url) for card in cards]
        if args.details:
            for book in page_books:
                add_details(session, book)
                time.sleep(DELAY_SECONDS)
        books += page_books
        print(f"page {page}: {len(page_books)} books (total {len(books)})")

        next_link = soup.select_one("li.next a")
        if not next_link:
            break
        url = urljoin(url, next_link["href"])
        time.sleep(DELAY_SECONDS)

    with open(f"{args.out}.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(books[0].keys()))
        writer.writeheader()
        writer.writerows(books)

    try:
        import pandas as pd
        pd.DataFrame(books).to_excel(f"{args.out}.xlsx", index=False)
        print(f"Saved {len(books)} books to {args.out}.csv and {args.out}.xlsx")
    except ImportError:
        print(f"Saved {len(books)} books to {args.out}.csv (install pandas + openpyxl for Excel)")


if __name__ == "__main__":
    main()
