from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import Payment
from app.db.session import get_db
from app.schemas.payment import ErrorOut, PaymentCreate, PaymentOut

router = APIRouter(prefix="/payments", tags=["Pagamentos"])


@router.post(
    "",
    response_model=PaymentOut,
    status_code=201,
    summary="Criar pagamento via Pix",
    responses={
        422: {"description": "Dados inválidos"},
        502: {"model": ErrorOut, "description": "Falha no gateway de pagamento"},
    },
)
def create_payment(data: PaymentCreate, db: Session = Depends(get_db)):
    payment = Payment(
        description=data.description,
        amount=data.amount,
        customer_name=data.customer_name,
        customer_email=data.customer_email,
        customer_document=data.customer_document,
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


@router.get(
    "/{payment_id}",
    response_model=PaymentOut,
    summary="Consultar pagamento",
    responses={404: {"model": ErrorOut, "description": "Pagamento não encontrado"}},
)
def get_payment(payment_id: str, db: Session = Depends(get_db)):
    payment = db.get(Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    return payment