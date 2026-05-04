from fastapi import FastAPI
from .database import Base, engine
from .routers import huespedes

# Crear tablas automáticamente
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Huéspedes Service",
    version="1.0.0"
)

# Registrar router
app.include_router(huespedes.router)