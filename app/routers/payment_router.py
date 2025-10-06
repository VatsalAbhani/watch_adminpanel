from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.payment_schema import UpiPayment, CodPayment, PaymentResponse
from app.services.payment_service import process_upi_payment, process_cod_payment, get_user_payments
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/payments", tags=["payments"])

@router.post("/upi", response_model=PaymentResponse)
def process_upi(
    upi_payment: UpiPayment,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        payment_data = upi_payment.dict()
        return process_upi_payment(db, payment_data, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/cod", response_model=PaymentResponse)
def process_cod(
    cod_payment: CodPayment,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        payment_data = cod_payment.dict()
        return process_cod_payment(db, payment_data, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/my-payments", response_model=list[PaymentResponse])
def get_my_payments(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return get_user_payments(db, current_user.id)