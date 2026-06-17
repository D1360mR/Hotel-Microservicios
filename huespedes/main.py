# huespedes/main.py  —  Puerto 8001
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from datetime import datetime
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Huespedes", version="1.0.0")


# ── Schemas ──────────────────────────────────────────────────────────────────

class HuespedCreate(BaseModel):
    nombre:   str
    email:    EmailStr
    password: str


class HuespedPublico(BaseModel):
    id_huesped:        int
    nombre:    str
    email:     str
    creado_en: datetime

    class Config:
        from_attributes = True


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.post("/huespedes/", response_model=HuespedPublico, status_code=201)
def crear_huesped(huesped: HuespedCreate, db: Session = Depends(get_db)):
    existe = db.query(models.Huesped).filter(models.Huesped.email == huesped.email).first()
    if existe:
        raise HTTPException(409, "Email ya registrado")
    nuevo = models.Huesped(
        nombre=huesped.nombre,
        email=huesped.email,
        password=huesped.password,
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@app.get("/huespedes/buscar/{email}", response_model=HuespedPublico)
def huesped_email(email: EmailStr, db: Session = Depends(get_db)):
    huesped = db.query(models.Huesped).filter(models.Huesped.email == email).first()
    if not huesped:
        raise HTTPException(404, f"Huesped con email {email} no encontrado")
    return huesped

@app.get("/huespedes/{huesped_id}", response_model=HuespedPublico)
def obtener_huesped(huesped_id: int, db: Session = Depends(get_db)):
    huesped = db.query(models.Huesped).filter(models.Huesped.id_huesped == huesped_id).first()
    if not huesped:
        raise HTTPException(404, f"Huesped {huesped_id} no encontrado")
    return huesped


@app.get("/huespedes/", response_model=list[HuespedPublico])
def listar_huespedes(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    return db.query(models.Huesped).offset(skip).limit(limit).all()





@app.delete("/huespedes/reset", status_code=200)
def reset_huespedes(db: Session = Depends(get_db)):
    eliminados = db.query(models.Huesped).delete()
    db.commit()
    return {"mensaje": f"{eliminados} huespedes eliminados"}