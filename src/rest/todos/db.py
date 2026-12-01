"""MongoDB connection management.

The client is created once per process and reused
"""
import os
from functools import lru_cache
from pymongo import MongoClient
from pymongo.database import Database

DEFAULT_MONGO_HOST = "localhost"
DEFAULT_MONGO_PORT = 27017
DEFAULT_DB_NAME = "test_db"
SERVER_SELECTION_TIMEOUT_MS = 3000


@lru_cache(maxsize=1)
def get_client() -> MongoClient:
    host = os.environ.get("MONGO_HOST", DEFAULT_MONGO_HOST)
    port = int(os.environ.get("MONGO_PORT", DEFAULT_MONGO_PORT))
    return MongoClient(
        host,
        port,
        serverSelectionTimeoutMS=SERVER_SELECTION_TIMEOUT_MS,
        tz_aware=True,
    )


def get_database() -> Database:
    db_name = os.environ.get("MONGO_DB_NAME", DEFAULT_DB_NAME)
    return get_client()[db_name]