# incidencias/main.py  —  Puerto 8008
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Incidencias", version="1.0.0")


# ── Schemas ───────────────────────────────────────────────────────────────────

class CategoriaIncidencia(str, Enum):
    mantenimiento = "mantenimiento"
    limpieza      = "limpieza"
    seguridad     = "seguridad"
    otro          = "otro"


class PrioridadIncidencia(str, Enum):
    baja    = "baja"
    media   = "media"
    alta    = "alta"
    critica = "critica"


class EstadoIncidencia(str, Enum):
    abierta    = "abierta"
    en_proceso = "en_proceso"
    resuelta   = "resuelta"
    cerrada    = "cerrada"


class IncidenciaCreate(BaseModel):
    titulo:        str = Field(..., min_length=5)
    descripcion:   str = Field(..., min_length=10)
    categoria:     CategoriaIncidencia
    prioridad:     PrioridadIncidencia = PrioridadIncidencia.media
    reportado_por: Optional[int] = None
    habitacion_id: Optional[int] = None


class IncidenciaUpdate(BaseModel):
    estado:     Optional[EstadoIncidencia] = None
    asignado_a: Optional[int] = None
    prioridad:  Optional[PrioridadIncidencia] = None


class IncidenciaPublica(BaseModel):
    id_incidencia: int
    titulo:        str
    descripcion:   str
    categoria:     str
    prioridad:     str
    estado:        str
    reportado_por: Optional[int]
    asignado_a:    Optional[int]
    habitacion_id: Optional[int]
    creado_en:     datetime
    resuelto_en:   Optional[datetime]

    class Config:
        from_attributes = True


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/incidencias/", response_model=list[IncidenciaPublica])
def listar(estado: Optional[str] = None,
           categoria: Optional[str] = None,
           prioridad: Optional[str] = None,
           db: Session = Depends(get_db)):
    q = db.query(models.Incidencia)
    if estado:
        q = q.filter(models.Incidencia.estado == estado)
    if categoria:
        q = q.filter(models.Incidencia.categoria == categoria)
    if prioridad:
        q = q.filter(models.Incidencia.prioridad == prioridad)
    return q.all()


@app.get("/incidencias/{iid}", response_model=IncidenciaPublica)
def obtener(iid: int, db: Session = Depends(get_db)):
    i = db.query(models.Incidencia).filter(models.Incidencia.id_incidencia == iid).first()
    if not i:
        raise HTTPException(404, "Incidencia no encontrada")
    return i


@app.post("/incidencias/crear", response_model=IncidenciaPublica, status_code=201)
def crear_incidencia(inc: IncidenciaCreate, db: Session = Depends(get_db)):
    nueva = models.Incidencia(**inc.dict())
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva


@app.patch("/incidencias/{iid}", response_model=IncidenciaPublica)
def actualizar_incidencia(iid: int, datos: IncidenciaUpdate, db: Session = Depends(get_db)):
    i = db.query(models.Incidencia).filter(models.Incidencia.id_incidencia == iid).first()
    if not i:
        raise HTTPException(404, "Incidencia no encontrada")

    for campo, valor in datos.dict(exclude_none=True).items():
        setattr(i, campo, valor)

    # Si se marca como resuelta, registrar la fecha
    if datos.estado in (EstadoIncidencia.resuelta, EstadoIncidencia.cerrada):
        i.resuelto_en = datetime.utcnow()

    db.commit()
    db.refresh(i)
    return i


@app.delete("/incidencias/reset", status_code=200)
def reset_incidencias(db: Session = Depends(get_db)):
    eliminados = db.query(models.Incidencia).delete()
    db.commit()
    return {"mensaje": f"{eliminados} incidencias eliminadas"}
