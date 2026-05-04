from fastapi import FastAPI
from .database import Base, engine
from .routers import reservas

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Reservas Service",
    version="1.0.0"
)

app.include_router(reservas.router)