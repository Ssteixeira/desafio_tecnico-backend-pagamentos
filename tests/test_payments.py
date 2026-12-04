import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import Base, get_db
from app.gateways.base import GatewayError, GatewayResult, GatewayTimeout
from app.main import app
from app.routers.payments import get_gateway

engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestingSession = sessionmaker(bind=engine, autoflush=False)

VALID_PAYLOAD = {
    "description": "E-book Python",
    "amount": "49.90",
    "customer_name": "Maria Silva",
    "customer_email": "maria@exemplo.com",
    "customer_document": "111.444.777-35",
}


class FakeGateway:
    def create_pix(self, payment):
        return GatewayResult(trade_no="T123", status="PROCESSING", qr_code="000201fake", pay_url=None)


class FailingGateway:
    def __init__(self, error):
        self.error = error

    def create_pix(self, payment):
        raise self.error


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)

    def override_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_gateway] = lambda: FakeGateway()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_create_payment_success(client):
    response = client.post("/payments", json=VALID_PAYLOAD)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PROCESSING"
    assert body["pix_qr_code"] == "000201fake"


def test_create_payment_invalid_cpf(client):
    response = client.post("/payments", json={**VALID_PAYLOAD, "customer_document": "123.456.789-00"})
    assert response.status_code == 422


def test_create_payment_invalid_amount(client):
    response = client.post("/payments", json={**VALID_PAYLOAD, "amount": "0"})
    assert response.status_code == 422


def test_get_payment_found(client):
    created = client.post("/payments", json=VALID_PAYLOAD).json()
    response = client.get(f"/payments/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_payment_not_found(client):
    response = client.get("/payments/nao-existe")
    assert response.status_code == 404


def test_gateway_error_returns_502(client):
    app.dependency_overrides[get_gateway] = lambda: FailingGateway(GatewayError("falhou"))
    response = client.post("/payments", json=VALID_PAYLOAD)
    assert response.status_code == 502


def test_gateway_timeout_returns_504(client):
    app.dependency_overrides[get_gateway] = lambda: FailingGateway(GatewayTimeout("demorou"))
    response = client.post("/payments", json=VALID_PAYLOAD)
    assert response.status_code == 504

def test_list_payments_filter_by_status(client):
    client.post("/payments", json=VALID_PAYLOAD)
    assert len(client.get("/payments").json()) == 1
    assert len(client.get("/payments?status=PROCESSING").json()) == 1
    assert client.get("/payments?status=PAID").json() == []
    assert client.get("/payments?status=INVALID").status_code == 422