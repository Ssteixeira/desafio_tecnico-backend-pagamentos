from datetime import datetime

import httpx

from app.core.config import settings
from app.db.models import Payment
from app.gateways.base import GatewayError, GatewayResult, GatewayTimeout

SUCCESS_CODE = "10000"


class PagsmileGateway:
    def create_pix(self, payment: Payment) -> GatewayResult:
        payload = {
            "app_id": settings.pagsmile_app_id,
            "method": "PIX",
            "out_trade_no": payment.id,
            "notify_url": settings.pagsmile_notify_url,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "subject": payment.description,
            "order_amount": f"{payment.amount:.2f}",
            "order_currency": payment.currency,
            "buyer_id": payment.id,
            "customer": {
                "name": payment.customer_name,
                "email": payment.customer_email,
                "identify": {"type": "CPF", "number": payment.customer_document},
            },
        }
        headers = {
            "Content-Type": "application/json; charset=UTF-8",
            "Authorization": f"Basic {settings.pagsmile_token}",
        }

        try:
            response = httpx.post(
                f"{settings.pagsmile_base_url}/trade/pay",
                json=payload,
                headers=headers,
                timeout=settings.pagsmile_timeout,
            )
        except httpx.TimeoutException as exc:
            raise GatewayTimeout("O gateway de pagamento não respondeu a tempo") from exc
        except httpx.HTTPError as exc:
            raise GatewayError("Não foi possível conectar ao gateway de pagamento") from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise GatewayError("Resposta inválida do gateway de pagamento") from exc

        if data.get("code") != SUCCESS_CODE:
            reason = data.get("sub_msg") or data.get("msg") or "erro desconhecido"
            raise GatewayError(f"Gateway recusou o pagamento: {reason}")

        return GatewayResult(
            trade_no=data.get("trade_no"),
            status=data.get("trade_status"),
            qr_code=data.get("qr_code"),
            pay_url=data.get("pay_url"),
        )