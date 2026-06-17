# huespedes/models.py
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from .database import Base



class Huesped(Base):
    __tablename__ = "huespedes"

    id_huesped = Column(Integer, primary_key=True, index=True)
    nombre    = Column(String(100),  nullable=False)
    email     = Column(String(100),  unique=True, index=True, nullable=False)
    password  = Column(String(255),  nullable=False)
    creado_en = Column(DateTime, default=datetime.utcnow)
