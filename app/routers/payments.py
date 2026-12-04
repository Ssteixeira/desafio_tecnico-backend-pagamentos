from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.models import Payment
from app.db.session import get_db
from app.gateways.base import GatewayError, GatewayTimeout
from app.gateways.pagsmile import PagsmileGateway
from app.schemas.payment import ErrorOut, PaymentCreate, PaymentOut
from app.services import payment_service

router = APIRouter(prefix="/payments", tags=["Pagamentos"])


def get_gateway():
    return PagsmileGateway()


@router.post(
    "",
    response_model=PaymentOut,
    status_code=201,
    summary="Criar pagamento via Pix",
    responses={
        422: {"description": "Dados inválidos"},
        502: {"model": ErrorOut, "description": "Falha no gateway de pagamento"},
        504: {"model": ErrorOut, "description": "Gateway de pagamento não respondeu a tempo"},
    },
)
def create_payment(
    data: PaymentCreate,
    db: Session = Depends(get_db),
    gateway=Depends(get_gateway),
):
    try:
        return payment_service.create_payment(db, data, gateway)
    except GatewayTimeout as exc:
        raise HTTPException(status_code=504, detail=str(exc))
    except GatewayError as exc:
        raise HTTPException(status_code=502, detail=str(exc))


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