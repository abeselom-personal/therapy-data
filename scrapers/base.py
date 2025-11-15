# scrapers/base.py
from core.models import Provider


class BaseScraper:
    def scrape(self) -> Provider:
        raise NotImplementedError
