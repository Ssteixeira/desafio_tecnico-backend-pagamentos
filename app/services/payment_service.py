from sqlalchemy.orm import Session

from app.db.models import Payment, PaymentStatus
from app.gateways.base import GatewayError
from app.schemas.payment import PaymentCreate


def create_payment(db: Session, data: PaymentCreate, gateway) -> Payment:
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

    try:
        result = gateway.create_pix(payment)
    except GatewayError as exc:
        payment.status = PaymentStatus.FAILED
        payment.failure_reason = str(exc)[:255]
        db.commit()
        raise

    payment.status = PaymentStatus.PROCESSING
    payment.gateway_reference = result.trade_no
    payment.pix_qr_code = result.qr_code or result.pay_url
    db.commit()
    db.refresh(payment)
    return payment