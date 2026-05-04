from sqlalchemy import Column, Integer, String, Float
from .database import Base

class Habitacion(Base):
    __tablename__ = "habitaciones"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(Integer, unique=True, nullable=False)
    tipo = Column(String(50), nullable=False)        # Ej: simple, doble, suite
    precio = Column(Float, nullable=False)
    capacidad = Column(Integer, nullable=False)