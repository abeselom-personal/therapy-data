# helpers/save_to_json.py
import json
from dataclasses import fields, is_dataclass
from datetime import datetime
from typing import List, Union


def serialize(obj):
    if is_dataclass(obj):
        return {f.name: serialize(getattr(obj, f.name)) for f in fields(obj)}
    elif isinstance(obj, list):
        return [serialize(v) for v in obj]
    elif isinstance(obj, dict):
        return {k: serialize(v) for k, v in obj.items()}
    return obj


def save_to_json(providers: List[Union[dict, object]], filename: str = None):
    if not filename:
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"providers_{timestamp}.json"
    try:
        serialized = [
            serialize(p) if not isinstance(p, dict) else p for p in providers
        ]
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(serialized, f, ensure_ascii=False, indent=4)
        print(f"✅ Saved {len(providers)} records to {filename}")
    except Exception as e:
        print(f"❌ Failed to save providers to JSON: {e}")
