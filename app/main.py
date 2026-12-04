from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.config import settings
from app.db.session import Base, engine
from app.routers import payments


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    description="Criação e consulta de pagamentos Pix integrada ao sandbox da Pagsmile.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(payments.router)