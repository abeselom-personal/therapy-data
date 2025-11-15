# scrapers/base.py
import asyncio

import aiohttp

from core.models import Provider


class BaseScraper:
    def __init__(self, max_concurrent=10):
        self.max_concurrent = max_concurrent
        self.session = None

    async def setup(self):
        """Setup session with sensible defaults"""
        timeout = aiohttp.ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(timeout=timeout)

    async def close(self):
        if self.session:
            await self.session.close()

    async def fetch(self, url):
        """Simple page fetch with error handling"""
        try:
            async with self.session.get(url) as response:
                return await response.text()
        except Exception as e:
            print(f"Failed to fetch {url}: {e}")
            return None

    async def scrape_user(self, user_id):
        """Scrape a single user - override this in child classes"""
        raise NotImplementedError

    async def scrape_all_users(self, user_ids):
        """Scrape all users with concurrency control"""
        if not self.session:
            await self.setup()

        semaphore = asyncio.Semaphore(self.max_concurrent)

        async def scrape_with_semaphore(user_id):
            async with semaphore:
                return await self.scrape_user(user_id)

        # Run all scrapes concurrently with limits
        tasks = [scrape_with_semaphore(user_id) for user_id in user_ids]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Filter out failures and exceptions
        successful_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"Failed to scrape user {user_ids[i]}: {result}")
            elif result is not None:
                successful_results.append(result)

        return successful_results
