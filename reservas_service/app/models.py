from sqlalchemy import Column, Integer, Date, Float, Index
from .database import Base

class Reserva(Base):
    __tablename__ = "reservas"

    id = Column(Integer, primary_key=True, index=True)

    huesped_id = Column(Integer, nullable=False, index=True)
    habitacion_id = Column(Integer, nullable=False, index=True)

    fecha_inicio = Column(Date, nullable=False)
    fecha_fin = Column(Date, nullable=False)

    total = Column(Float, nullable=False)

# Índice útil para búsquedas por rango
Index("idx_reserva_habitacion_fechas", Reserva.habitacion_id, Reserva.fecha_inicio, Reserva.fecha_fin)