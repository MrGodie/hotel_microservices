from pydantic import BaseModel, field_validator
from datetime import date

class ReservaBase(BaseModel):
    huesped_id: int
    habitacion_id: int
    fecha_inicio: date
    fecha_fin: date

    @field_validator("fecha_fin")
    @classmethod
    def validar_fechas(cls, v, info):
        fecha_inicio = info.data.get("fecha_inicio")

        if fecha_inicio and v <= fecha_inicio:
            raise ValueError("fecha_fin debe ser mayor que fecha_inicio")

        return v


class ReservaCreate(ReservaBase):
    pass


class Reserva(ReservaBase):
    id: int
    total: float

    class Config:
        from_attributes = True