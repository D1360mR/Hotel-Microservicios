# facturas/main.py  —  Puerto 8007
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Facturas", version="1.0.0")

IVA = 0.16   # 16 %


# ── Schemas ───────────────────────────────────────────────────────────────────

class Concepto(BaseModel):
    descripcion:     str
    cantidad:        int = Field(..., gt=0)
    precio_unitario: float = Field(..., gt=0)

    @property
    def subtotal(self) -> float:
        return round(self.cantidad * self.precio_unitario, 2)


class FacturaCreate(BaseModel):
    reserva_id: int
    cliente_id: int
    pago_id:    Optional[int] = None
    conceptos:  list[Concepto]


class EstadoFactura(str, Enum):
    emitida   = "emitida"
    pagada    = "pagada"
    cancelada = "cancelada"


class FacturaPublica(BaseModel):
    id_factura: int
    reserva_id: int
    cliente_id: int
    pago_id:    Optional[int]
    conceptos:  list[dict]
    subtotal:   float
    impuestos:  float
    total:      float
    estado:     str
    emitida_en: datetime

    class Config:
        from_attributes = True


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/facturas/", response_model=list[FacturaPublica])
def listar(cliente_id: Optional[int] = None,
           reserva_id: Optional[int] = None,
           db: Session = Depends(get_db)):
    q = db.query(models.Factura)
    if cliente_id:
        q = q.filter(models.Factura.cliente_id == cliente_id)
    if reserva_id:
        q = q.filter(models.Factura.reserva_id == reserva_id)
    return q.all()


@app.get("/facturas/{fid}", response_model=FacturaPublica)
def obtener(fid: int, db: Session = Depends(get_db)):
    f = db.query(models.Factura).filter(models.Factura.id_factura == fid).first()
    if not f:
        raise HTTPException(404, "Factura no encontrada")
    return f


@app.post("/facturas/crear", response_model=FacturaPublica, status_code=201)
def crear_factura(factura: FacturaCreate, db: Session = Depends(get_db)):
    conceptos_lista = []
    subtotal = 0.0
    for c in factura.conceptos:
        sub = round(c.cantidad * c.precio_unitario, 2)
        conceptos_lista.append({
            "descripcion":     c.descripcion,
            "cantidad":        c.cantidad,
            "precio_unitario": c.precio_unitario,
            "subtotal":        sub,
        })
        subtotal += sub

    subtotal   = round(subtotal, 2)
    impuestos  = round(subtotal * IVA, 2)
    total      = round(subtotal + impuestos, 2)

    nueva = models.Factura(
        reserva_id=factura.reserva_id,
        cliente_id=factura.cliente_id,
        pago_id=factura.pago_id,
        conceptos=conceptos_lista,
        subtotal=subtotal,
        impuestos=impuestos,
        total=total,
    )
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva


@app.patch("/facturas/{fid}/estado", response_model=FacturaPublica)
def cambiar_estado(fid: int, estado: EstadoFactura, db: Session = Depends(get_db)):
    f = db.query(models.Factura).filter(models.Factura.id_factura == fid).first()
    if not f:
        raise HTTPException(404, "Factura no encontrada")
    f.estado = estado
    db.commit()
    db.refresh(f)
    return f


@app.delete("/facturas/reset", status_code=200)
def reset_facturas(db: Session = Depends(get_db)):
    eliminados = db.query(models.Factura).delete()
    db.commit()
    return {"mensaje": f"{eliminados} facturas eliminadas"}
