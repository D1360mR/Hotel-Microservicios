# reservas/schemas.py
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class EstadoReserva(str, Enum):
    pendiente  = "pendiente"
    confirmada = "confirmada"
    cancelada  = "cancelada"

class ItemReserva(BaseModel):
    habitacion_id: int
    cantidad: int = Field(..., gt=0)

class ReservaCreate(BaseModel):
    huesped_id: int
    habitaciones: list[ItemReserva]

class ItemDetalle(BaseModel):
    habitacion_id: int
    type: str
    precio_noche: float
    cantidad: int
    subtotal: float

    class Config:
        from_attributes = True # Permite leer objetos de SQLAlchemy

class ReservaPublica(BaseModel):
    id: int
    huesped_id: int
    habitaciones: list[ItemDetalle]
    total: float
    estado: EstadoReserva
    creado_en: str

    class Config:
        from_attributes = True