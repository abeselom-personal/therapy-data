# scrapers/site1.py
from core.models import Provider
from scrapers.base import BaseScraper


class Site1Scraper(BaseScraper):
    def scrape(self) -> Provider:
        p = Provider()
        # fill scraped fields
        return p
