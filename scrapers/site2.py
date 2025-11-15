# scrapers/site2.py
from core.models import Provider
from scrapers.base import BaseScraper


class Site2Scraper(BaseScraper):
    def scrape(self) -> Provider:
        p = Provider()
        return p
