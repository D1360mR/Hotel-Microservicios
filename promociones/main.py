# promociones/main.py  —  Puerto 8009
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Promociones", version="1.0.0")


# ── Schemas ───────────────────────────────────────────────────────────────────

class TipoPromocion(str, Enum):
    porcentaje = "porcentaje"
    monto_fijo = "monto_fijo"


class PromocionCreate(BaseModel):
    codigo:       str = Field(..., min_length=3, max_length=50)
    descripcion:  str = Field(..., min_length=5)
    tipo:         TipoPromocion
    valor:        float = Field(..., gt=0)
    usos_maximos: Optional[int] = Field(None, gt=0)
    valida_desde: datetime
    valida_hasta: datetime


class PromocionPublica(BaseModel):
    id_promocion:  int
    codigo:        str
    descripcion:   str
    tipo:          str
    valor:         float
    usos_maximos:  Optional[int]
    usos_actuales: int
    activa:        bool
    valida_desde:  datetime
    valida_hasta:  datetime
    creado_en:     datetime

    class Config:
        from_attributes = True


class AplicarPromocion(BaseModel):
    codigo: str
    monto:  float = Field(..., gt=0)


class ResultadoAplicacion(BaseModel):
    codigo:    str
    descuento: float
    total:     float
    mensaje:   str


# ── Datos iniciales ───────────────────────────────────────────────────────────

def seed(db: Session):
    if db.query(models.Promocion).count() == 0:
        db.add_all([
            models.Promocion(
                codigo="BIENVENIDO10",
                descripcion="10% de descuento para clientes nuevos",
                tipo="porcentaje",
                valor=10.0,
                usos_maximos=100,
                valida_desde=datetime(2025, 1, 1),
                valida_hasta=datetime(2026, 12, 31),
            ),
            models.Promocion(
                codigo="VERANO50",
                descripcion="$50 de descuento en temporada de verano",
                tipo="monto_fijo",
                valor=50.0,
                usos_maximos=50,
                valida_desde=datetime(2025, 6, 1),
                valida_hasta=datetime(2025, 8, 31),
            ),
        ])
        db.commit()


@app.on_event("startup")
def startup():
    db = next(get_db())
    seed(db)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/promociones/", response_model=list[PromocionPublica])
def listar(solo_activas: bool = False, db: Session = Depends(get_db)):
    q = db.query(models.Promocion)
    if solo_activas:
        ahora = datetime.utcnow()
        q = q.filter(
            models.Promocion.activa == True,
            models.Promocion.valida_desde <= ahora,
            models.Promocion.valida_hasta >= ahora,
        )
    return q.all()


@app.get("/promociones/{pid}", response_model=PromocionPublica)
def obtener(pid: int, db: Session = Depends(get_db)):
    p = db.query(models.Promocion).filter(models.Promocion.id_promocion == pid).first()
    if not p:
        raise HTTPException(404, "Promoción no encontrada")
    return p


@app.get("/promociones/codigo/{codigo}", response_model=PromocionPublica)
def buscar_codigo(codigo: str, db: Session = Depends(get_db)):
    p = db.query(models.Promocion).filter(models.Promocion.codigo == codigo.upper()).first()
    if not p:
        raise HTTPException(404, "Código de promoción no encontrado")
    return p


@app.post("/promociones/crear", response_model=PromocionPublica, status_code=201)
def crear_promocion(promo: PromocionCreate, db: Session = Depends(get_db)):
    if promo.valida_hasta <= promo.valida_desde:
        raise HTTPException(400, "La fecha de fin debe ser posterior a la de inicio")
    if db.query(models.Promocion).filter(
            models.Promocion.codigo == promo.codigo.upper()).first():
        raise HTTPException(409, "El código ya existe")

    datos = promo.dict()
    datos["codigo"] = datos["codigo"].upper()
    nueva = models.Promocion(**datos)
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva


@app.post("/promociones/aplicar", response_model=ResultadoAplicacion)
def aplicar_promocion(datos: AplicarPromocion, db: Session = Depends(get_db)):
    p = db.query(models.Promocion).filter(
        models.Promocion.codigo == datos.codigo.upper()).first()
    if not p:
        raise HTTPException(404, "Código de promoción no encontrado")

    ahora = datetime.utcnow()
    if not p.activa:
        raise HTTPException(400, "La promoción no está activa")
    if ahora < p.valida_desde or ahora > p.valida_hasta:
        raise HTTPException(400, "La promoción está fuera de su período de validez")
    if p.usos_maximos and p.usos_actuales >= p.usos_maximos:
        raise HTTPException(400, "La promoción ha alcanzado su límite de usos")

    if p.tipo == "porcentaje":
        descuento = round(datos.monto * (p.valor / 100), 2)
    else:
        descuento = min(p.valor, datos.monto)

    total = round(datos.monto - descuento, 2)

    # Registrar uso
    p.usos_actuales += 1
    db.commit()

    return ResultadoAplicacion(
        codigo=p.codigo,
        descuento=descuento,
        total=total,
        mensaje=f"Promoción aplicada: {p.descripcion}",
    )


@app.patch("/promociones/{pid}/activar", response_model=PromocionPublica)
def toggle_activa(pid: int, activa: bool, db: Session = Depends(get_db)):
    p = db.query(models.Promocion).filter(models.Promocion.id_promocion == pid).first()
    if not p:
        raise HTTPException(404, "Promoción no encontrada")
    p.activa = activa
    db.commit()
    db.refresh(p)
    return p


@app.delete("/promociones/reset", status_code=200)
def reset_promociones(db: Session = Depends(get_db)):
    db.query(models.Promocion).delete()
    db.commit()
    seed(db)
    return {"mensaje": "Promociones restablecidas a datos iniciales"}
