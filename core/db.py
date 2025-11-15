# core/db.py
from pymongo import MongoClient

from config.settings import MONGO_COLLECTION, MONGO_DB, MONGO_URI

client = MongoClient(MONGO_URI)
db = client[MONGO_DB]
collection = db[MONGO_COLLECTION]
print(f"Database Connected to :{MONGO_DB}")


def save_provider(provider):
    collection.update_one(
        {"urls": {"$in": provider.urls}},
        {"$set": provider.to_json()},
        upsert=True,
    )
