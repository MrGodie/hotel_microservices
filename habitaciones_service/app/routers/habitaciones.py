from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .. import models, schemas, database

router = APIRouter(
    prefix="/habitaciones",
    tags=["Habitaciones"]
)

# ---------------------------
# Dependency DB
# ---------------------------
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------
# CREATE
# ---------------------------
@router.post("/", response_model=schemas.Habitacion, status_code=status.HTTP_201_CREATED)
def crear(habitacion: schemas.HabitacionCreate, db: Session = Depends(get_db)):
    db_obj = models.Habitacion(**habitacion.dict())

    try:
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="El número de habitación ya existe"
        )


# ---------------------------
# READ ALL
# ---------------------------
@router.get("/", response_model=list[schemas.Habitacion])
def listar(db: Session = Depends(get_db)):
    return db.query(models.Habitacion).all()


# ---------------------------
# READ BY ID
# ---------------------------
@router.get("/{hid}", response_model=schemas.Habitacion)
def obtener(hid: int, db: Session = Depends(get_db)):
    h = db.get(models.Habitacion, hid)

    if not h:
        raise HTTPException(
            status_code=404,
            detail="Habitación no encontrada"
        )

    return h


# ---------------------------
# UPDATE
# ---------------------------
@router.put("/{hid}", response_model=schemas.Habitacion)
def actualizar(hid: int, datos: schemas.HabitacionCreate, db: Session = Depends(get_db)):
    h = db.get(models.Habitacion, hid)

    if not h:
        raise HTTPException(404, "Habitación no encontrada")

    for key, value in datos.dict().items():
        setattr(h, key, value)

    try:
        db.commit()
        db.refresh(h)
        return h

    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Número de habitación duplicado")


# ---------------------------
# DELETE
# ---------------------------
@router.delete("/{hid}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(hid: int, db: Session = Depends(get_db)):
    h = db.get(models.Habitacion, hid)

    if not h:
        raise HTTPException(404, "Habitación no encontrada")

    db.delete(h)
    db.commit()
    return None


# ---------------------------
# EXTRA: Buscar por número
# ---------------------------
@router.get("/numero/{numero}", response_model=schemas.Habitacion)
def obtener_por_numero(numero: int, db: Session = Depends(get_db)):
    h = db.query(models.Habitacion).filter(
        models.Habitacion.numero == numero
    ).first()

    if not h:
        raise HTTPException(404, "Habitación no encontrada")

    return h