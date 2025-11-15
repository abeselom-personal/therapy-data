# main.py
import asyncio
import time

from core.db import db
from scrapers.therapyfinder import TherapyFinderScraper


async def main():
    print("🚀 Starting TherapyFinder Scraper...")

    scraper = TherapyFinderScraper()

    try:
        start_time = time.time()

        # Scrape all providers
        providers = await scraper.scrape()

        print(f"\nScraping completed. Found {len(providers)} providers")
        print("Starting to save to database...")

        # Save providers one by one (reliable)
        saved_count = 0
        for i, provider in enumerate(providers):
            if await db.save_provider(provider):
                saved_count += 1

            # Progress update every 100 providers
            if (i + 1) % 100 == 0:
                print(f"Saved {i + 1}/{len(providers)} providers...")

        elapsed = time.time() - start_time
        print(
            f"\n🎉 Completed! Saved {saved_count}/{len(providers)} providers in {elapsed:.2f} seconds"
        )

    except Exception as e:
        print(f"❌ Scraping failed: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
