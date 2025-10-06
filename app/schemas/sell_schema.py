from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .user_schema import UserResponse

class SellRequestBase(BaseModel):
    brand: str
    model: str
    description: Optional[str] = None
    asking_price: float
    condition: str

class SellRequestCreate(SellRequestBase):
    pass

class SellRequestUpdate(BaseModel):
    status: str

class SellRequestResponse(SellRequestBase):
    id: int
    user_id: int
    status: str
    created_at: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True