from sqlalchemy.orm import Session, joinedload
from app.models.order_model import Order
from app.models.watch_model import Watch
from app.schemas.order_schema import OrderCreate

def get_orders(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Order).options(
        joinedload(Order.user),
        joinedload(Order.watch)
    ).offset(skip).limit(limit).all()

def get_orders_by_user(db: Session, user_id: int):
    return db.query(Order).filter(Order.user_id == user_id).options(
        joinedload(Order.user),
        joinedload(Order.watch)
    ).all()

def get_order_by_id(db: Session, order_id: int):
    return db.query(Order).filter(Order.id == order_id).options(
        joinedload(Order.user),
        joinedload(Order.watch)
    ).first()

def create_order(db: Session, order: OrderCreate, user_id: int):
    # Get the watch to calculate total price and check stock
    watch = db.query(Watch).filter(Watch.id == order.watch_id).first()
    if not watch:
        raise ValueError("Watch not found")
    
    if watch.stock_quantity < order.quantity:
        raise ValueError("Insufficient stock")
    
    # Calculate total price
    total_price = watch.price * order.quantity
    
    # Create order
    db_order = Order(
        **order.dict(),
        user_id=user_id,
        total_price=total_price
    )
    
    # Update stock
    watch.stock_quantity -= order.quantity
    if watch.stock_quantity == 0:
        watch.in_stock = False
    
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order

def update_order_status(db: Session, order_id: int, status: str):
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if db_order:
        db_order.status = status
        db.commit()
        db.refresh(db_order)
    return db_order