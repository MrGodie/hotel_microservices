from pydantic import BaseModel

class HabitacionBase(BaseModel):
    numero: int
    tipo: str
    precio: float
    capacidad: int

class HabitacionCreate(HabitacionBase):
    pass

class Habitacion(HabitacionBase):
    id: int

    class Config:
        from_attributes = True