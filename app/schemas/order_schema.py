from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from .user_schema import UserResponse
from .watch_schema import WatchResponse

class OrderBase(BaseModel):
    watch_id: int
    quantity: int = 1
    shipping_address: str

class OrderCreate(OrderBase):
    pass

class OrderResponse(BaseModel):
    id: int
    user_id: int
    watch_id: int
    quantity: int
    total_price: float
    status: str
    shipping_address: str
    created_at: datetime
    user: Optional[UserResponse] = None
    watch: Optional[WatchResponse] = None

    class Config:
        from_attributes = True