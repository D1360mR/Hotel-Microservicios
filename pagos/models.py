from sqlalchemy import Column, Integer, Float, String, DateTime
from datetime import datetime
from .database import Base


class Pago(Base):
    __tablename__ = "pagos"

    id_pago    = Column(Integer, primary_key=True, index=True)
    reserva_id = Column(Integer, nullable=False, index=True)
    cliente_id = Column(Integer, nullable=False, index=True)
    monto      = Column(Float, nullable=False)
    metodo     = Column(String(50), nullable=False)   # efectivo, tarjeta, transferencia
    estado     = Column(String(50), default="pendiente")  # pendiente, completado, fallido, reembolsado
    referencia = Column(String(100), nullable=True)
    creado_en  = Column(DateTime, default=datetime.utcnow)
