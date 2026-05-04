from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date

from .. import models, schemas, database
from ..services.clients import existe_huesped, obtener_habitacion

router = APIRouter(prefix="/reservas", tags=["Reservas"])


# ---------------------------
# DB
# ---------------------------
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------
# Helper: validar traslape
# ---------------------------
def hay_conflicto(db: Session, habitacion_id: int, inicio: date, fin: date, exclude_id: int | None = None):
    q = db.query(models.Reserva).filter(
        models.Reserva.habitacion_id == habitacion_id,
        models.Reserva.fecha_inicio < fin,
        models.Reserva.fecha_fin > inicio,
    )
    if exclude_id:
        q = q.filter(models.Reserva.id != exclude_id)
    return db.query(q.exists()).scalar()


# ---------------------------
# CREATE
# ---------------------------
@router.post("/", response_model=schemas.Reserva, status_code=status.HTTP_201_CREATED)
def crear(data: schemas.ReservaCreate, db: Session = Depends(get_db)):
    # 1) Validar huésped
    if not existe_huesped(data.huesped_id):
        raise HTTPException(404, "Huésped no existe")

    # 2) Validar habitación
    habitacion = obtener_habitacion(data.habitacion_id)
    if not habitacion:
        raise HTTPException(404, "Habitación no existe")

    # 3) Validar disponibilidad
    if hay_conflicto(db, data.habitacion_id, data.fecha_inicio, data.fecha_fin):
        raise HTTPException(400, "La habitación no está disponible en ese rango")

    # 4) Calcular total (simple)
    precio = habitacion.get("precio", 0)
    noches = (data.fecha_fin - data.fecha_inicio).days
    total = noches * precio

    db_obj = models.Reserva(**data.dict(), total=total)

    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


# ---------------------------
# READ ALL
# ---------------------------
@router.get("/", response_model=list[schemas.Reserva])
def listar(db: Session = Depends(get_db)):
    return db.query(models.Reserva).all()


# ---------------------------
# READ BY ID
# ---------------------------
@router.get("/{rid}", response_model=schemas.Reserva)
def obtener(rid: int, db: Session = Depends(get_db)):
    r = db.get(models.Reserva, rid)
    if not r:
        raise HTTPException(404, "Reserva no encontrada")
    return r


# ---------------------------
# UPDATE
# ---------------------------
@router.put("/{rid}", response_model=schemas.Reserva)
def actualizar(rid: int, data: schemas.ReservaCreate, db: Session = Depends(get_db)):
    r = db.get(models.Reserva, rid)
    if not r:
        raise HTTPException(404, "Reserva no encontrada")

    # Validaciones externas
    if not existe_huesped(data.huesped_id):
        raise HTTPException(404, "Huésped no existe")

    habitacion = obtener_habitacion(data.habitacion_id)
    if not habitacion:
        raise HTTPException(404, "Habitación no existe")

    # Disponibilidad (excluyendo la propia reserva)
    if hay_conflicto(db, data.habitacion_id, data.fecha_inicio, data.fecha_fin, exclude_id=rid):
        raise HTTPException(400, "La habitación no está disponible en ese rango")

    # Recalcular total
    noches = (data.fecha_fin - data.fecha_inicio).days
    precio = habitacion.get("precio", 0)
    total = noches * precio

    # Update
    r.huesped_id = data.huesped_id
    r.habitacion_id = data.habitacion_id
    r.fecha_inicio = data.fecha_inicio
    r.fecha_fin = data.fecha_fin
    r.total = total

    db.commit()
    db.refresh(r)
    return r


# ---------------------------
# DELETE
# ---------------------------
@router.delete("/{rid}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(rid: int, db: Session = Depends(get_db)):
    r = db.get(models.Reserva, rid)
    if not r:
        raise HTTPException(404, "Reserva no encontrada")

    db.delete(r)
    db.commit()
    return None