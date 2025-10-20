from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class WatchBase(BaseModel):
    brand: str
    model: str
    description: Optional[str] = None
    price: float
    image_url: Optional[str] = None
    stock_quantity: int = 0

class WatchCreate(WatchBase):
    pass

class WatchUpdate(BaseModel):
    brand: Optional[str] = None
    model: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    image_url: Optional[str] = None
    stock_quantity: Optional[int] = None

class WatchResponse(WatchBase):
    id: int
    in_stock: bool
    created_at: datetime

    class Config:
        from_attributes = True