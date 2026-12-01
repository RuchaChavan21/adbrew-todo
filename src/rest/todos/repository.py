"""Data access layer for todos module that talks to mongoDB"""
from datetime import datetime, timezone
from typing import List

from pymongo import ASCENDING
from pymongo.collection import Collection


class TodoRepository:
    """Persists and retrieves todo documents from collection"""

    def __init__(self, collection: Collection) -> None:
        self._collection = collection

    def list_all(self) -> List[dict]:
        cursor = self._collection.find().sort("created_at", ASCENDING)
        return [self._to_dict(document) for document in cursor]

    def create(self, description: str) -> dict:
        document = {
            "description": description,
            "created_at": self._now(),
        }
        result = self._collection.insert_one(document)
        document["_id"] = result.inserted_id
        return self._to_dict(document)

    @staticmethod
    def _now() -> datetime:
        """Current UTC time truncated to milliseconds to match BSON date precision"""
        now = datetime.now(timezone.utc)
        return now.replace(microsecond=(now.microsecond // 1000) * 1000)

    @staticmethod
    def _to_dict(document: dict) -> dict:
        """Convert a Mongo document into the API's representation."""
        return {
            "id": str(document["_id"]),
            "description": document["description"],
            "created_at": document["created_at"].isoformat(),
        }