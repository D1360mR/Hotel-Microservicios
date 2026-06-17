from sqlalchemy import Column, Integer, String, Float
from .database import Base


class Habitacion(Base):
    __tablename__ = "habitaciones"

    id_habitacion = Column(Integer, primary_key=True, index=True)
    type      = Column(String(100),  nullable=False)
    disponibles = Column(Integer, nullable=False, default=0)
    precio_noche      = Column(Float,   nullable=False)
    descripcion = Column(String(255),  nullable=True)
