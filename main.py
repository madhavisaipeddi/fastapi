"""
FastAPI REST API Sample
Run with: uvicorn main:app --reload
Docs at:  http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

app = FastAPI(
    title="Fast REST API",
    description="A sample CRUD REST API built with FastAPI",
    version="1.0.0",
)

# ─── Models ────────────────────────────────────────────────────────────────────

class ItemBase(BaseModel):
    name: str = Field(..., example="Widget")
    description: Optional[str] = Field(None, example="A really useful widget")
    price: float = Field(..., gt=0, example=9.99)

class ItemCreate(ItemBase):
    pass

class Item(ItemBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─── In-Memory "Database" ──────────────────────────────────────────────────────

db: dict[int, Item] = {}
_next_id = 1


# ─── Routes ────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    """Health check."""
    return {"status": "ok", "message": "Fast REST API is running 🚀"}


@app.get("/items", response_model=list[Item], tags=["Items"])
def list_items():
    """Return all items."""
    return list(db.values())


@app.post("/items", response_model=Item, status_code=status.HTTP_201_CREATED, tags=["Items"])
def create_item(payload: ItemCreate):
    """Create a new item."""
    global _next_id
    item = Item(id=_next_id, created_at=datetime.utcnow(), **payload.model_dump())
    db[_next_id] = item
    _next_id += 1
    return item


@app.get("/items/{item_id}", response_model=Item, tags=["Items"])
def get_item(item_id: int):
    """Fetch a single item by ID."""
    item = db.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return item


@app.put("/items/{item_id}", response_model=Item, tags=["Items"])
def update_item(item_id: int, payload: ItemCreate):
    """Replace an existing item."""
    if item_id not in db:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    updated = Item(id=item_id, created_at=db[item_id].created_at, **payload.model_dump())
    db[item_id] = updated
    return updated


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Items"])
def delete_item(item_id: int):
    """Delete an item."""
    if item_id not in db:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    del db[item_id]