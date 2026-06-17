from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from .database import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id_cliente = Column(Integer, primary_key=True, index=True)
    nombre     = Column(String(100), nullable=False)
    email      = Column(String(100), unique=True, index=True, nullable=False)
    telefono   = Column(String(20), nullable=True)
    direccion  = Column(String(255), nullable=True)
    documento  = Column(String(50), unique=True, nullable=True)  # DNI / Pasaporte
    creado_en  = Column(DateTime, default=datetime.utcnow)
