from sqlalchemy.orm import Session, joinedload
from app.models.sell_model import SellRequest
from app.schemas.sell_schema import SellRequestCreate, SellRequestUpdate

def get_sell_requests(db: Session, skip: int = 0, limit: int = 100):
    return db.query(SellRequest).options(
        joinedload(SellRequest.user)
    ).offset(skip).limit(limit).all()

def get_sell_requests_by_user(db: Session, user_id: int):
    return db.query(SellRequest).filter(SellRequest.user_id == user_id).options(
        joinedload(SellRequest.user)
    ).all()

def get_sell_request_by_id(db: Session, sell_request_id: int):
    return db.query(SellRequest).filter(SellRequest.id == sell_request_id).options(
        joinedload(SellRequest.user)
    ).first()

def create_sell_request(db: Session, sell_request: SellRequestCreate, user_id: int):
    db_sell_request = SellRequest(
        **sell_request.dict(),
        user_id=user_id
    )
    db.add(db_sell_request)
    db.commit()
    db.refresh(db_sell_request)
    return db_sell_request

def update_sell_request_status(db: Session, sell_request_id: int, sell_request: SellRequestUpdate):
    db_sell_request = db.query(SellRequest).filter(SellRequest.id == sell_request_id).first()
    if db_sell_request:
        update_data = sell_request.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_sell_request, field, value)
        db.commit()
        db.refresh(db_sell_request)
    return db_sell_request