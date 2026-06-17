from sqlalchemy import Column, Integer, Float, String, DateTime, Boolean
from datetime import datetime
from .database import Base


class Promocion(Base):
    __tablename__ = "promociones"

    id_promocion  = Column(Integer, primary_key=True, index=True)
    codigo        = Column(String(50), unique=True, nullable=False, index=True)
    descripcion   = Column(String(255), nullable=False)
    tipo          = Column(String(50), nullable=False)   # porcentaje, monto_fijo
    valor         = Column(Float, nullable=False)         # % o monto según tipo
    usos_maximos  = Column(Integer, nullable=True)        # None = ilimitado
    usos_actuales = Column(Integer, default=0)
    activa        = Column(Boolean, default=True)
    valida_desde  = Column(DateTime, nullable=False)
    valida_hasta  = Column(DateTime, nullable=False)
    creado_en     = Column(DateTime, default=datetime.utcnow)
