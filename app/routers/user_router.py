from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas.watch_schema import WatchResponse
from app.schemas.order_schema import OrderResponse, OrderCreate
from app.schemas.sell_schema import SellRequestResponse, SellRequestCreate
from app.services.watch_service import get_watches, get_watch_by_id
from app.services.order_service import create_order, get_orders_by_user
from app.services.sell_service import create_sell_request, get_sell_requests_by_user
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/user", tags=["user"])

# Watch browsing (for users)
@router.get("/watches", response_model=List[WatchResponse])
def browse_watches(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_watches(db, skip=skip, limit=limit)

@router.get("/watches/{watch_id}", response_model=WatchResponse)
def get_watch_details(watch_id: int, db: Session = Depends(get_db)):
    watch = get_watch_by_id(db, watch_id=watch_id)
    if watch is None:
        raise HTTPException(status_code=404, detail="Watch not found")
    return watch

# User Orders
@router.post("/orders", response_model=OrderResponse)
def user_create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        return create_order(db, order, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/orders", response_model=List[OrderResponse])
def user_get_orders(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return get_orders_by_user(db, current_user.id)

# User Sell Requests
@router.post("/sell-requests", response_model=SellRequestResponse)
def user_create_sell_request(
    request: SellRequestCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return create_sell_request(db, request, current_user.id)

@router.get("/sell-requests", response_model=List[SellRequestResponse])
def user_get_sell_requests(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return get_sell_requests_by_user(db, current_user.id)