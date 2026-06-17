from sqlalchemy import Column, Integer, Float, String, JSON, DateTime
from datetime import datetime
from .database import Base


class Factura(Base):
    __tablename__ = "facturas"

    id_factura = Column(Integer, primary_key=True, index=True)
    reserva_id = Column(Integer, nullable=False, index=True)
    cliente_id = Column(Integer, nullable=False, index=True)
    pago_id    = Column(Integer, nullable=True, index=True)
    # conceptos: lista de {descripcion, cantidad, precio_unitario, subtotal}
    conceptos  = Column(JSON, nullable=False)
    subtotal   = Column(Float, nullable=False)
    impuestos  = Column(Float, nullable=False, default=0.0)
    total      = Column(Float, nullable=False)
    estado     = Column(String(50), default="emitida")  # emitida, pagada, cancelada
    emitida_en = Column(DateTime, default=datetime.utcnow)
