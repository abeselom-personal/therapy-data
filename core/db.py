# core/db.py
from threading import Lock

from pymongo import MongoClient

from config.settings import MONGO_COLLECTION, MONGO_DB, MONGO_URI


class Database:
    def __init__(self):
        self.client = MongoClient(MONGO_URI, maxPoolSize=1000)
        self.db = self.client[MONGO_DB]
        self.collection = self.db[MONGO_COLLECTION]
        self.lock = Lock()
        print(f"Database Connected to: {MONGO_DB}")

    async def save_provider(self, provider):
        """Save single provider - reliable one-by-one saving"""
        try:
            with self.lock:
                self.collection.update_one(
                    {"urls": {"$in": provider.urls}},
                    {"$set": provider.to_json()},
                    upsert=True,
                )
            return True
        except Exception as e:
            print(f"Error saving provider: {e}")
            return False

    async def save_providers_batch(self, providers):
        """Batch save with fallback to individual saves"""
        success_count = 0
        for provider in providers:
            if await self.save_provider(provider):
                success_count += 1
        return success_count


# Global instance
db = Database()
