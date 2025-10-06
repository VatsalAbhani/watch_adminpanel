from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .user_schema import UserResponse
from .order_schema import OrderResponse

class PaymentBase(BaseModel):
    order_id: int
    payment_method: str
    amount: float

class UpiPayment(PaymentBase):
    upi_id: str

class CodPayment(PaymentBase):
    pass

class PaymentResponse(BaseModel):
    id: int
    order_id: int
    user_id: int
    amount: float
    payment_method: str
    payment_status: str
    transaction_id: Optional[str]
    upi_id: Optional[str]
    created_at: datetime
    user: Optional[UserResponse] = None
    order: Optional[OrderResponse] = None

    class Config:
        from_attributes = True