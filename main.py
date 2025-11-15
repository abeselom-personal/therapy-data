# main.py
from core.db import save_provider
from scrapers.site1 import Site1Scraper
from scrapers.site2 import Site2Scraper


def run():
    scrapers = [
        Site1Scraper(),
        Site2Scraper(),
    ]
    for scraper in scrapers:
        provider = scraper.scrape()
        save_provider(provider)


if __name__ == "__main__":
    run()
