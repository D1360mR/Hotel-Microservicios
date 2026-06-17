# reservas/models.py
from sqlalchemy import Column, Integer, Float, String, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Reserva(Base):
    __tablename__ = "reservas"

    id = Column(Integer, primary_key=True, index=True)
    huesped_id = Column(Integer, nullable=False)
    total = Column(Float, nullable=False)
    estado = Column(String(100), default="confirmada")
    creado_en = Column(String(100), nullable=False)

    # Relación con la tabla de detalles
    habitaciones = relationship("ReservaDetalle", back_populates="reserva", cascade="all, delete-orphan")

class ReservaDetalle(Base):
    __tablename__ = "reserva_detalles"

    id = Column(Integer, primary_key=True, index=True)
    reserva_id = Column(Integer, ForeignKey("reservas.id"))
    habitacion_id = Column(Integer, nullable=False)
    type = Column(String(100), nullable=False)
    precio_noche = Column(Float, nullable=False)
    cantidad = Column(Integer, nullable=False)
    subtotal = Column(Float, nullable=False)

    reserva = relationship("Reserva", back_populates="habitaciones")