from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas.watch_schema import WatchResponse, WatchCreate, WatchUpdate
from app.schemas.sell_schema import SellRequestResponse, SellRequestUpdate
from app.schemas.order_schema import OrderResponse
from app.services.watch_service import create_watch, update_watch, delete_watch, get_watches
from app.services.sell_service import get_sell_requests, update_sell_request_status
from app.services.order_service import get_orders
from app.utils.dependencies import get_current_admin

router = APIRouter(prefix="/admin", tags=["admin"])

# Watch Management (Admin only)
@router.post("/watches", response_model=WatchResponse)
def admin_create_watch(
    watch: WatchCreate, 
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return create_watch(db, watch)

@router.get("/watches", response_model=List[WatchResponse])
def admin_get_watches(
    skip: int = 0, 
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return get_watches(db, skip=skip, limit=limit)

@router.put("/watches/{watch_id}", response_model=WatchResponse)
def admin_update_watch(
    watch_id: int, 
    watch: WatchUpdate, 
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    db_watch = update_watch(db, watch_id=watch_id, watch=watch)
    if db_watch is None:
        raise HTTPException(status_code=404, detail="Watch not found")
    return db_watch

@router.delete("/watches/{watch_id}")
def admin_delete_watch(
    watch_id: int, 
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    db_watch = delete_watch(db, watch_id=watch_id)
    if db_watch is None:
        raise HTTPException(status_code=404, detail="Watch not found")
    return {"message": "Watch deleted successfully"}

# Sell Request Management (Admin only)
@router.get("/sell-requests", response_model=List[SellRequestResponse])
def admin_get_sell_requests(
    skip: int = 0, 
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return get_sell_requests(db, skip=skip, limit=limit)

@router.put("/sell-requests/{request_id}", response_model=SellRequestResponse)
def admin_update_sell_request(
    request_id: int, 
    request: SellRequestUpdate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    db_request = update_sell_request_status(db, request_id, request)
    if db_request is None:
        raise HTTPException(status_code=404, detail="Sell request not found")
    return db_request

# Order Management (Admin view)
@router.get("/orders", response_model=List[OrderResponse])
def admin_get_orders(
    skip: int = 0, 
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return get_orders(db, skip=skip, limit=limit)