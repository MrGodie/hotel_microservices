from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .. import models, schemas, database

router = APIRouter(
    prefix="/huespedes",
    tags=["Huéspedes"]
)

# ---------------------------
# DB Dependency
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
@router.post("/", response_model=schemas.Huesped, status_code=status.HTTP_201_CREATED)
def crear(huesped: schemas.HuespedCreate, db: Session = Depends(get_db)):
    db_obj = models.Huesped(**huesped.dict())

    try:
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="El email ya está registrado"
        )


# ---------------------------
# READ ALL
# ---------------------------
@router.get("/", response_model=list[schemas.Huesped])
def listar(db: Session = Depends(get_db)):
    return db.query(models.Huesped).all()


# ---------------------------
# READ BY ID
# ---------------------------
@router.get("/{hid}", response_model=schemas.Huesped)
def obtener(hid: int, db: Session = Depends(get_db)):
    h = db.get(models.Huesped, hid)

    if not h:
        raise HTTPException(404, "Huésped no encontrado")

    return h


# ---------------------------
# UPDATE
# ---------------------------
@router.put("/{hid}", response_model=schemas.Huesped)
def actualizar(hid: int, datos: schemas.HuespedCreate, db: Session = Depends(get_db)):
    h = db.get(models.Huesped, hid)

    if not h:
        raise HTTPException(404, "Huésped no encontrado")

    for key, value in datos.dict().items():
        setattr(h, key, value)

    try:
        db.commit()
        db.refresh(h)
        return h

    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Email duplicado")


# ---------------------------
# DELETE
# ---------------------------
@router.delete("/{hid}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(hid: int, db: Session = Depends(get_db)):
    h = db.get(models.Huesped, hid)

    if not h:
        raise HTTPException(404, "Huésped no encontrado")

    db.delete(h)
    db.commit()
    return None


# ---------------------------
# EXTRA: Buscar por email
# ---------------------------
@router.get("/email/{email}", response_model=schemas.Huesped)
def obtener_por_email(email: str, db: Session = Depends(get_db)):
    h = db.query(models.Huesped).filter(
        models.Huesped.email == email
    ).first()

    if not h:
        raise HTTPException(404, "Huésped no encontrado")

    return h