# app/db.py
import os
from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB", "task_planner")

_client: Optional[AsyncIOMotorClient] = None
_db = None


def connect():
    """
    Create global client and db objects. Call on app startup.
    """
    global _client, _db
    if _client is None:
        if not MONGO_URI:
            raise RuntimeError("MONGO_URI not set")
        _client = AsyncIOMotorClient(MONGO_URI)
        _db = _client[MONGO_DB]
    return _db


def close():
    """
    Close the motor client if present.
    """
    global _client
    if _client:
        _client.close()


async def save_plan(plan: Dict[str, Any]) -> str:
    """
    Insert a plan dict into 'plans' collection. Returns inserted id (str).
    """
    db = connect()
    if db is None:
        raise RuntimeError("DB not connected")
    result = await db.plans.insert_one(plan)
    return str(result.inserted_id)


async def get_plan(plan_id: str) -> Optional[Dict[str, Any]]:
    """
    Fetch plan by its ObjectId string.
    """
    db = connect()
    if db is None:
        raise RuntimeError("DB not connected")
    try:
        oid = ObjectId(plan_id)
    except Exception:
        # not a valid ObjectId
        return None
    doc = await db.plans.find_one({"_id": oid})
    if doc:
        # convert _id to string for JSON-serializable response
        doc["_id"] = str(doc["_id"])
    return doc


async def list_plans(limit: int = 20) -> List[Dict[str, Any]]:
    """
    Return recent plans sorted by insertion time desc.
    """
    db = connect()
    if db is None:
        raise RuntimeError("DB not connected")
    cursor = db.plans.find().sort([("_id", -1)]).limit(limit)
    items = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        items.append(doc)
    return items
