from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from .database import Base


class Empleado(Base):
    __tablename__ = "empleados"

    id_empleado  = Column(Integer, primary_key=True, index=True)
    nombre       = Column(String(100), nullable=False)
    email        = Column(String(100), unique=True, index=True, nullable=False)
    puesto       = Column(String(100), nullable=False)
    departamento = Column(String(100), nullable=False)
    salario      = Column(Float, nullable=False)
    telefono     = Column(String(20), nullable=True)
    creado_en    = Column(DateTime, default=datetime.utcnow)
