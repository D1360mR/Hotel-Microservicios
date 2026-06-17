from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from .database import Base


class Incidencia(Base):
    __tablename__ = "incidencias"

    id_incidencia = Column(Integer, primary_key=True, index=True)
    titulo        = Column(String(200), nullable=False)
    descripcion   = Column(Text, nullable=False)
    categoria     = Column(String(100), nullable=False)  # mantenimiento, limpieza, seguridad, otro
    prioridad     = Column(String(50), default="media")  # baja, media, alta, critica
    estado        = Column(String(50), default="abierta")  # abierta, en_proceso, resuelta, cerrada
    reportado_por = Column(Integer, nullable=True)   # id_empleado o id_cliente
    asignado_a    = Column(Integer, nullable=True)   # id_empleado
    habitacion_id = Column(Integer, nullable=True)
    creado_en     = Column(DateTime, default=datetime.utcnow)
    resuelto_en   = Column(DateTime, nullable=True)
