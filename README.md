# Product and price scraper

**Problem:** A webshop owner checks a competitor's prices and stock by hand every week: 1,000 products, an afternoon of copy-paste.

**Solution:** One command collects every product (title, price, rating, stock, category) into Excel or CSV, ready to compare or import.

This demo uses [books.toscrape.com](https://books.toscrape.com), a site made for scraping practice. The same approach works for public product listings, directories, property listings and job boards.

```
python scrape_books.py --pages 2 --details
```

```
page 1: 20 books (total 20)
page 2: 20 books (total 40)
Saved 40 books to books.csv and books.xlsx
```

| title | price_gbp | rating | in_stock | stock_count | category |
| --- | --- | --- | --- | --- | --- |
| A Light in the Attic | 51.77 | 3 | True | 22 | Poetry |
| Tipping the Velvet | 53.74 | 1 | True | 20 | Historical Fiction |
| Soumission | 50.10 | 1 | True | 20 | Fiction |

## What it does
- Follows pagination automatically (all 50 pages = 1,000 products)
- Optionally opens every product page for extra fields (`--details`)
- Waits between requests and retries on errors, so it is polite to the site and doesn't crash halfway
- Saves to CSV (opens in Excel with correct characters) and `.xlsx`

## Run it yourself
```
pip install -r requirements.txt
python scrape_books.py              # all pages, listing fields only
python scrape_books.py --details    # plus stock count, UPC, category
```

**Rules I follow:** public data only, respect the site's terms and robots.txt, no logins, paywalls or personal data.

**Need data collected for your business?** Fixed price from $300. [Email me](mailto:johanasgerpryds@gmail.com) · +45 30 25 35 93 · Kolding, Denmark
