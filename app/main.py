from fastapi import FastAPI
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os

app = FastAPI(
    title="Student Demo API",
    description="A simple API to demonstrate FastAPI with MongoDB",
    version="1.0.0",
)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_URI)
db = client["demodb"]


class Item(BaseModel):
    name: str
    description: str = None


def serialize_objectid(obj):
    if isinstance(obj, ObjectId):
        return str(obj)
    return obj


@app.get("/")
async def root():
    return {"message": "Welcome to the Student Demo API!"}


@app.get("/items")
async def get_items():
    items_cursor = db.items.find()
    items = await items_cursor.to_list(length=100)
    result = []
    for item in items:
        item["_id"] = str(item["_id"])
        result.append(item)
    return result


@app.post("/items")
async def create_item(item: Item):
    item_dict = jsonable_encoder(item.dict())
    result = await db.items.insert_one(item_dict)

    return jsonable_encoder(
        {
            "id": str(result.inserted_id),
            "name": item_dict.get("name"),
            "description": item_dict.get("description"),
        }
    )


@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "connected" if client else "disconnected"}


@app.get("/count")
async def get_item_count():
    count = await db.items.count_documents({})
    return {"total_items": count}
