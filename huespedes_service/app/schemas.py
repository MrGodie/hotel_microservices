from pydantic import BaseModel, EmailStr

class HuespedBase(BaseModel):
    nombre: str
    email: EmailStr

class HuespedCreate(HuespedBase):
    pass

class Huesped(HuespedBase):
    id: int

    class Config:
        from_attributes = True