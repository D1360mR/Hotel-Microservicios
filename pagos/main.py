# pagos/main.py  —  Puerto 8006
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
from sqlalchemy.orm import Session
import httpx

from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Pagos", version="1.0.0")

RESERVAS_URL = "http://localhost:8003"
CLIENTES_URL = "http://localhost:8005"


# ── Schemas ───────────────────────────────────────────────────────────────────

class MetodoPago(str, Enum):
    efectivo     = "efectivo"
    tarjeta      = "tarjeta"
    transferencia = "transferencia"


class EstadoPago(str, Enum):
    pendiente   = "pendiente"
    completado  = "completado"
    fallido     = "fallido"
    reembolsado = "reembolsado"


class PagoCreate(BaseModel):
    reserva_id: int
    cliente_id: int
    monto:      float = Field(..., gt=0)
    metodo:     MetodoPago
    referencia: Optional[str] = None


class PagoPublico(BaseModel):
    id_pago:    int
    reserva_id: int
    cliente_id: int
    monto:      float
    metodo:     str
    estado:     str
    referencia: Optional[str]
    creado_en:  datetime

    class Config:
        from_attributes = True


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/pagos/", response_model=list[PagoPublico])
def listar(reserva_id: Optional[int] = None,
           cliente_id: Optional[int] = None,
           db: Session = Depends(get_db)):
    q = db.query(models.Pago)
    if reserva_id:
        q = q.filter(models.Pago.reserva_id == reserva_id)
    if cliente_id:
        q = q.filter(models.Pago.cliente_id == cliente_id)
    return q.all()


@app.get("/pagos/{pid}", response_model=PagoPublico)
def obtener(pid: int, db: Session = Depends(get_db)):
    p = db.query(models.Pago).filter(models.Pago.id_pago == pid).first()
    if not p:
        raise HTTPException(404, "Pago no encontrado")
    return p


@app.post("/pagos/crear", response_model=PagoPublico, status_code=201)
async def crear_pago(pago: PagoCreate, db: Session = Depends(get_db)):
    # Verificar que el cliente existe
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{CLIENTES_URL}/clientes/{pago.cliente_id}")
        if resp.status_code == 404:
            raise HTTPException(404, "Cliente no encontrado")

    nuevo = models.Pago(
        reserva_id=pago.reserva_id,
        cliente_id=pago.cliente_id,
        monto=pago.monto,
        metodo=pago.metodo,
        estado=EstadoPago.completado,   # simplificado: se marca directamente como completado
        referencia=pago.referencia,
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@app.patch("/pagos/{pid}/estado", response_model=PagoPublico)
def cambiar_estado(pid: int, estado: EstadoPago, db: Session = Depends(get_db)):
    p = db.query(models.Pago).filter(models.Pago.id_pago == pid).first()
    if not p:
        raise HTTPException(404, "Pago no encontrado")
    p.estado = estado
    db.commit()
    db.refresh(p)
    return p


@app.delete("/pagos/reset", status_code=200)
def reset_pagos(db: Session = Depends(get_db)):
    eliminados = db.query(models.Pago).delete()
    db.commit()
    return {"mensaje": f"{eliminados} pagos eliminados"}
