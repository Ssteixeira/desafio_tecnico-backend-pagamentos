from dataclasses import dataclass


class GatewayError(Exception):
    """Falha ao se comunicar com o gateway de pagamento."""


class GatewayTimeout(GatewayError):
    """O gateway não respondeu a tempo."""


@dataclass
class GatewayResult:
    trade_no: str | None
    status: str | None
    qr_code: str | None
    pay_url: str | None