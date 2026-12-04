import re
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from app.db.models import PaymentStatus


def _valid_cpf(cpf: str) -> bool:
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for i in (9, 10):
        total = sum(int(cpf[n]) * (i + 1 - n) for n in range(i))
        if (total * 10 % 11) % 10 != int(cpf[i]):
            return False
    return True


class PaymentCreate(BaseModel):
    description: str = Field(min_length=3, max_length=128, examples=["E-book Python"])
    amount: Decimal = Field(ge=Decimal("0.10"), le=Decimal("50000"), decimal_places=2, examples=["49.90"])
    customer_name: str = Field(min_length=2, max_length=100, examples=["Maria Silva"])
    customer_email: EmailStr = Field(examples=["maria@exemplo.com"])
    customer_document: str = Field(description="CPF, com ou sem pontuação", examples=["111.444.777-35"])

    @field_validator("customer_document")
    @classmethod
    def validate_cpf(cls, value: str) -> str:
        digits = re.sub(r"\D", "", value)
        if not _valid_cpf(digits):
            raise ValueError("CPF inválido")
        return digits


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    description: str
    amount: Decimal
    currency: str
    status: PaymentStatus
    pix_qr_code: str | None
    failure_reason: str | None
    created_at: datetime


class ErrorOut(BaseModel):
    detail: str
