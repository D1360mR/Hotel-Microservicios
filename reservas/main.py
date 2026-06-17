# reservas/main.py  —  Puerto 8003
from fastapi import FastAPI, HTTPException, Depends
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
import httpx

from .schemas import EstadoReserva, ReservaCreate, ItemDetalle, ReservaPublica
from .database import engine, get_db
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Reservas", version="1.0.0")

HABITACIONES_URL = "http://localhost:8001"
HUESPEDES_URL  = "http://localhost:8002"

@app.post("/reservas/", response_model=ReservaPublica, status_code=201)
async def crear_reserva(reserva: ReservaCreate, db: Session = Depends(get_db)):
    async with httpx.AsyncClient() as client:
        # 1. Verificar huésped
        resp_h = await client.get(f"{HUESPEDES_URL}/huespedes/{reserva.huesped_id}")
        if resp_h.status_code == 404:
            raise HTTPException(404, "Huesped no encontrado")

        detalles_objetos = []
        total_acumulado = 0.0

        # 2. Verificar habitaciones y preparar objetos
        for item in reserva.habitaciones:
            resp_hab = await client.get(f"{HABITACIONES_URL}/habitaciones/{item.habitacion_id}")
            if resp_hab.status_code == 404:
                raise HTTPException(404, f"Habitacion {item.habitacion_id} no existe")
            
            habitacion = resp_hab.json()
            if habitacion["disponibles"] < item.cantidad:
                raise HTTPException(409, f"Stock insuficiente para '{habitacion['type']}'")
            
            sub_total = habitacion["precio_noche"] * item.cantidad
            
            # Creamos la instancia del modelo relacional
            detalle = models.ReservaDetalle(
                habitacion_id=item.habitacion_id,
                type=habitacion["type"],
                precio_noche=habitacion["precio_noche"],
                cantidad=item.cantidad,
                subtotal=sub_total
            )
            detalles_objetos.append(detalle)
            total_acumulado += sub_total

        # 3. Descontar stock (solo si todo lo anterior fue exitoso)
        for item in reserva.habitaciones:
            await client.patch(
                f"{HABITACIONES_URL}/habitaciones/{item.habitacion_id}/disponibles",
                json={"cantidad": -item.cantidad},
            )

    # 4. Guardar relacionalmente
    nueva_reserva = models.Reserva(
        huesped_id=reserva.huesped_id,
        total=round(total_acumulado, 2),
        estado=EstadoReserva.confirmada,
        creado_en=datetime.utcnow().isoformat(),
        habitaciones=detalles_objetos  # SQLAlchemy guarda automáticamente los detalles
    )
    
    db.add(nueva_reserva)
    db.commit()
    db.refresh(nueva_reserva)
    return nueva_reserva

@app.get("/reservas/{reserva_id}", response_model=ReservaPublica)
def obtener_reserva(reserva_id: int, db: Session = Depends(get_db)):
    r = db.query(models.Reserva).filter(models.Reserva.id == reserva_id).first()
    if not r:
        raise HTTPException(404, "Reserva no encontrada")
    return r

@app.get("/reservas/", response_model=list[ReservaPublica])
def listar_reservas(huesped_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(models.Reserva)
    if huesped_id:
        query = query.filter(models.Reserva.huesped_id == huesped_id)
    return query.all()

@app.delete("/reservas/reset", status_code=200)
def reset_reservas(db: Session = Depends(get_db)):
    db.query(models.ReservaDetalle).delete() # Limpiar detalles primero
    eliminados = db.query(models.Reserva).delete()
    db.commit()
    return {"mensaje": f"{eliminados} reservas eliminadas"}