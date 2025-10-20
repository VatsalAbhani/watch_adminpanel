# app/routers/public_router.py

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.sell_schema import SellRequestCreate, SellRequestResponse
from app.services import sell_service

# Define the router with a prefix that won't conflict with existing user/admin routes
router = APIRouter(
    prefix="/public", 
    tags=["Public"]
)

# Public endpoint to submit a sell request (requires no authentication)
@router.post(
    "/sell-requests", 
    response_model=SellRequestResponse,
    status_code=status.HTTP_201_CREATED
)
def create_public_sell_request(
    sell_request: SellRequestCreate, 
    db: Session = Depends(get_db)
):
    # WARNING: We use a placeholder user ID (1) for unauthenticated submissions.
    # Ensure a user with ID 1 exists in your database for this to work correctly.
    PUBLIC_USER_ID = 1 
    
    return sell_service.create_sell_request(db, sell_request, PUBLIC_USER_ID)