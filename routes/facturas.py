from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Factura, Cliente, DetallesProductos
from schemas import FacturaCreate, FacturaResponse
from datetime import datetime
import pytz

router = APIRouter(prefix="/facturas", tags=["facturas"])

TZ_COLOMBIA = pytz.timezone('America/Bogota')

@router.post("/", response_model=FacturaResponse)
def create_factura(factura: FacturaCreate, db: Session = Depends(get_db)):
    cliente = db.query(Cliente).filter(Cliente.id == factura.id_cliente).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")

    now_utc = datetime.utcnow().replace(tzinfo=pytz.utc)
    fecha_colombia = now_utc.astimezone(TZ_COLOMBIA)

    db_factura = Factura(
        val_tot_fac=0.0,
        fecha_fac=fecha_colombia, 
        id_cliente=factura.id_cliente
    )

    db.add(db_factura)
    db.commit()
    db.refresh(db_factura)
    
    cliente.numero_compra += 1
    db.commit()
    db.refresh(cliente)

    return db_factura

@router.get("/", response_model=List[FacturaResponse])
def read_facturas(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    facturas = db.query(Factura).offset(skip).limit(limit).all()
    return facturas

@router.get("/{nro_fac}", response_model=FacturaResponse)
def read_factura(nro_fac: int, db: Session = Depends(get_db)):
    db_factura = db.query(Factura).filter(Factura.nro_fac == nro_fac).first()
    if db_factura is None:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    return db_factura

@router.delete("/{nro_fac}", response_model=dict)
def delete_factura(nro_fac: int, db: Session = Depends(get_db)):
    db_factura = db.query(Factura).filter(Factura.nro_fac == nro_fac).first()
    if db_factura is None:
        raise HTTPException(status_code=404, detail="Factura no encontrada")

    detalles = db.query(DetallesProductos).filter(DetallesProductos.factura_id == nro_fac).all()
    if detalles:
        for detalle in detalles:
            db.delete(detalle)
        db.commit()
    
    cliente = db.query(Cliente).filter(Cliente.id == db_factura.id_cliente).first()
    if cliente and cliente.numero_compra > 0:
        cliente.numero_compra -= 1
    
    db.delete(db_factura)
    db.commit()
    return {"mensaje": "Factura y sus detalles eliminados correctamente", "nro_fac": nro_fac}