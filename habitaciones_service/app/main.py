from fastapi import FastAPI
from .database import Base, engine
from .routers import habitaciones

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Habitaciones Service",
    version="1.0.0"
)

app.include_router(habitaciones.router)