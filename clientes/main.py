# clientes/main.py  —  Puerto 8005
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Clientes", version="1.0.0")


# ── Schemas ───────────────────────────────────────────────────────────────────

class ClienteCreate(BaseModel):
    nombre:    str = Field(..., min_length=2)
    email:     EmailStr
    telefono:  Optional[str] = None
    direccion: Optional[str] = None
    documento: Optional[str] = None


class ClienteUpdate(BaseModel):
    nombre:    Optional[str] = None
    telefono:  Optional[str] = None
    direccion: Optional[str] = None
    documento: Optional[str] = None


class ClientePublico(BaseModel):
    id_cliente: int
    nombre:     str
    email:      str
    telefono:   Optional[str]
    direccion:  Optional[str]
    documento:  Optional[str]
    creado_en:  datetime

    class Config:
        from_attributes = True


# ── Datos iniciales ───────────────────────────────────────────────────────────

def seed(db: Session):
    if db.query(models.Cliente).count() == 0:
        db.add_all([
            models.Cliente(nombre="Carlos Ruiz", email="carlos.ruiz@email.com",
                           telefono="555-1001", documento="AB123456"),
            models.Cliente(nombre="Laura Sánchez", email="laura.sanchez@email.com",
                           telefono="555-1002", documento="CD789012"),
        ])
        db.commit()


@app.on_event("startup")
def startup():
    db = next(get_db())
    seed(db)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/clientes/", response_model=list[ClientePublico])
def listar(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    return db.query(models.Cliente).offset(skip).limit(limit).all()


@app.get("/clientes/{cid}", response_model=ClientePublico)
def obtener(cid: int, db: Session = Depends(get_db)):
    c = db.query(models.Cliente).filter(models.Cliente.id_cliente == cid).first()
    if not c:
        raise HTTPException(404, "Cliente no encontrado")
    return c


@app.get("/clientes/buscar/{email}", response_model=ClientePublico)
def buscar_por_email(email: str, db: Session = Depends(get_db)):
    c = db.query(models.Cliente).filter(models.Cliente.email == email).first()
    if not c:
        raise HTTPException(404, f"Cliente con email {email} no encontrado")
    return c


@app.post("/clientes/crear", response_model=ClientePublico, status_code=201)
def crear_cliente(cliente: ClienteCreate, db: Session = Depends(get_db)):
    if db.query(models.Cliente).filter(models.Cliente.email == cliente.email).first():
        raise HTTPException(409, "Email ya registrado")
    if cliente.documento and db.query(models.Cliente).filter(
            models.Cliente.documento == cliente.documento).first():
        raise HTTPException(409, "Documento ya registrado")
    nuevo = models.Cliente(**cliente.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@app.put("/clientes/{cid}", response_model=ClientePublico)
def actualizar_cliente(cid: int, datos: ClienteUpdate, db: Session = Depends(get_db)):
    c = db.query(models.Cliente).filter(models.Cliente.id_cliente == cid).first()
    if not c:
        raise HTTPException(404, "Cliente no encontrado")
    for campo, valor in datos.dict(exclude_none=True).items():
        setattr(c, campo, valor)
    db.commit()
    db.refresh(c)
    return c


@app.delete("/clientes/{cid}", status_code=200)
def eliminar_cliente(cid: int, db: Session = Depends(get_db)):
    c = db.query(models.Cliente).filter(models.Cliente.id_cliente == cid).first()
    if not c:
        raise HTTPException(404, "Cliente no encontrado")
    db.delete(c)
    db.commit()
    return {"mensaje": f"Cliente {cid} eliminado"}


@app.delete("/clientes/reset", status_code=200)
def reset_clientes(db: Session = Depends(get_db)):
    db.query(models.Cliente).delete()
    db.commit()
    seed(db)
    return {"mensaje": "Clientes restablecidos a datos iniciales"}
