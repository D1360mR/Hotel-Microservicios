# empleados/main.py  —  Puerto 8004
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Empleados", version="1.0.0")


# ── Schemas ───────────────────────────────────────────────────────────────────

class EmpleadoCreate(BaseModel):
    nombre:       str = Field(..., min_length=2)
    email:        EmailStr
    puesto:       str = Field(..., min_length=2)
    departamento: str = Field(..., min_length=2)
    salario:      float = Field(..., gt=0)
    telefono:     Optional[str] = None


class EmpleadoUpdate(BaseModel):
    nombre:       Optional[str] = None
    puesto:       Optional[str] = None
    departamento: Optional[str] = None
    salario:      Optional[float] = Field(None, gt=0)
    telefono:     Optional[str] = None


class EmpleadoPublico(BaseModel):
    id_empleado:  int
    nombre:       str
    email:        str
    puesto:       str
    departamento: str
    salario:      float
    telefono:     Optional[str]
    creado_en:    datetime

    class Config:
        from_attributes = True


# ── Datos iniciales ───────────────────────────────────────────────────────────

def seed(db: Session):
    if db.query(models.Empleado).count() == 0:
        db.add_all([
            models.Empleado(nombre="Ana García", email="ana.garcia@hotel.com",
                            puesto="Recepcionista", departamento="Recepción",
                            salario=18000.0, telefono="555-0001"),
            models.Empleado(nombre="Luis Pérez", email="luis.perez@hotel.com",
                            puesto="Chef Ejecutivo", departamento="Cocina",
                            salario=35000.0, telefono="555-0002"),
            models.Empleado(nombre="María López", email="maria.lopez@hotel.com",
                            puesto="Gerente General", departamento="Dirección",
                            salario=60000.0, telefono="555-0003"),
        ])
        db.commit()


@app.on_event("startup")
def startup():
    db = next(get_db())
    seed(db)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/empleados/", response_model=list[EmpleadoPublico])
def listar(departamento: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(models.Empleado)
    if departamento:
        q = q.filter(models.Empleado.departamento == departamento)
    return q.all()


@app.get("/empleados/{eid}", response_model=EmpleadoPublico)
def obtener(eid: int, db: Session = Depends(get_db)):
    e = db.query(models.Empleado).filter(models.Empleado.id_empleado == eid).first()
    if not e:
        raise HTTPException(404, "Empleado no encontrado")
    return e


@app.post("/empleados/crear", response_model=EmpleadoPublico, status_code=201)
def crear_empleado(empleado: EmpleadoCreate, db: Session = Depends(get_db)):
    existe = db.query(models.Empleado).filter(models.Empleado.email == empleado.email).first()
    if existe:
        raise HTTPException(409, "Email ya registrado")
    nuevo = models.Empleado(**empleado.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@app.put("/empleados/{eid}", response_model=EmpleadoPublico)
def actualizar_empleado(eid: int, datos: EmpleadoUpdate, db: Session = Depends(get_db)):
    e = db.query(models.Empleado).filter(models.Empleado.id_empleado == eid).first()
    if not e:
        raise HTTPException(404, "Empleado no encontrado")
    for campo, valor in datos.dict(exclude_none=True).items():
        setattr(e, campo, valor)
    db.commit()
    db.refresh(e)
    return e


@app.delete("/empleados/{eid}", status_code=200)
def eliminar_empleado(eid: int, db: Session = Depends(get_db)):
    e = db.query(models.Empleado).filter(models.Empleado.id_empleado == eid).first()
    if not e:
        raise HTTPException(404, "Empleado no encontrado")
    db.delete(e)
    db.commit()
    return {"mensaje": f"Empleado {eid} eliminado"}


@app.delete("/empleados/reset", status_code=200)
def reset_empleados(db: Session = Depends(get_db)):
    db.query(models.Empleado).delete()
    db.commit()
    seed(db)
    return {"mensaje": "Empleados restablecidos a datos iniciales"}
