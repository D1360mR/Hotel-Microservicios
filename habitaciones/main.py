# habitaciones/main.py  —  Puerto 8001
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Habitaciones", version="1.0.0")


# ── Schemas ──────────────────────────────────────────────────────────────────

class HabitacionCreate(BaseModel):
    type:      str   = Field(..., min_length=3)
    disponibles: int   = Field(..., ge=0)
    precio_noche:      float = Field(..., gt=0)
    descripcion: Optional[str] = None


class HabitacionPublica(HabitacionCreate):
    id_habitacion: int

    class Config:
        from_attributes = True


class StockUpdate(BaseModel):
    cantidad: int = Field(..., description="Negativo para reducir stock")


# ── Datos iniciales ───────────────────────────────────────────────────────────

def seed(db: Session):
    if db.query(models.Habitacion).count() == 0:
        db.add_all([
            models.Habitacion(type="Suite",disponibles=5, precio_noche=299.99, descripcion="Habitación de lujo con vista al mar"),
            models.Habitacion(type="Doble",disponibles=10, precio_noche=199.99, descripcion="Habitación doble con cama king-size"),
            models.Habitacion(type="Individual",disponibles=15, precio_noche=149.99, descripcion="Habitación individual con cama sencilla"),
        ])
        db.commit()


@app.on_event("startup")
def startup():
    db = next(get_db())
    seed(db)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/habitaciones/", response_model=list[HabitacionPublica])
def listar(db: Session = Depends(get_db)):
    return db.query(models.Habitacion).all()


@app.get("/habitaciones/{hid}", response_model=HabitacionPublica)
def obtener(hid: int, db: Session = Depends(get_db)):
    h = db.query(models.Habitacion).filter(models.Habitacion.id_habitacion == hid).first()
    if not h:
        raise HTTPException(404, "Habitación no encontrada")
    return h


@app.post("/habitaciones/crear", response_model=HabitacionPublica, status_code=201)
def crear_habitacion(habitacion: HabitacionCreate, db: Session = Depends(get_db)):
    nueva = models.Habitacion(**habitacion.dict())
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva


@app.delete("/habitaciones/reset", status_code=200)
def reset_habitaciones(db: Session = Depends(get_db)):
    db.query(models.Habitacion).delete()
    db.commit()
    seed(db)
    return {"mensaje": "Habitaciones restablecidas a datos iniciales"}


@app.patch("/habitaciones/{hid}/disponibles")
def actualizar_stock(hid: int, update: StockUpdate, db: Session = Depends(get_db)):
    h = db.query(models.Habitacion).filter(models.Habitacion.id_habitacion == hid).first()
    if not h:
        raise HTTPException(404, "Habitación no encontrada")
    nuevo_stock = h.disponibles + update.cantidad
    if nuevo_stock < 0:
        raise HTTPException(409, "Stock insuficiente")
    h.disponibles = nuevo_stock
    db.commit()
    return {"habitacion_id": hid, "disponibles_actual": nuevo_stock}
