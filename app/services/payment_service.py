from sqlalchemy.orm import Session, joinedload
from app.models.payment_model import Payment
from app.models.order_model import Order
from app.core.payment_gateway import payment_gateway
import secrets

def create_payment(db: Session, payment_data: dict, user_id: int):
    # Generate unique transaction ID
    transaction_id = f"TXN{secrets.token_hex(8).upper()}"
    
    db_payment = Payment(
        **payment_data,
        user_id=user_id,
        transaction_id=transaction_id
    )
    
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment

def process_upi_payment(db: Session, upi_data: dict, user_id: int):
    try:
        # Create payment intent with gateway
        payment_intent = payment_gateway.create_upi_payment(
            amount=upi_data['amount'],
            upi_id=upi_data['upi_id'],
            order_id=str(upi_data['order_id'])
        )
        
        # Store payment record
        payment_data = {
            "order_id": upi_data['order_id'],
            "payment_method": "upi",
            "amount": upi_data['amount'],
            "upi_id": upi_data['upi_id'],
            "payment_status": "completed"
        }
        
        return create_payment(db, payment_data, user_id)
    except Exception as e:
        raise ValueError(f"UPI payment failed: {str(e)}")

def process_cod_payment(db: Session, cod_data: dict, user_id: int):
    try:
        # Process COD
        result = payment_gateway.process_cod_payment(str(cod_data['order_id']))
        
        # Store payment record
        payment_data = {
            "order_id": cod_data['order_id'],
            "payment_method": "cod",
            "amount": cod_data['amount'],
            "payment_status": "confirmed"
        }
        
        payment = create_payment(db, payment_data, user_id)
        
        # Update order status
        order = db.query(Order).filter(Order.id == cod_data['order_id']).first()
        if order:
            order.status = "confirmed"
            db.commit()
        
        return payment
    except Exception as e:
        raise ValueError(f"COD payment failed: {str(e)}")

def get_payment_by_id(db: Session, payment_id: int):
    return db.query(Payment).filter(Payment.id == payment_id).options(
        joinedload(Payment.user),
        joinedload(Payment.order)
    ).first()

def get_user_payments(db: Session, user_id: int):
    return db.query(Payment).filter(Payment.user_id == user_id).options(
        joinedload(Payment.user),
        joinedload(Payment.order)
    ).all()