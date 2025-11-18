from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import DetallesProductos, Producto, Factura
from schemas import DetallesProductosCreate, DetallesProductosResponse
from typing import List

router = APIRouter(prefix="/detalles_productos", tags=["detalles_productos"])

@router.post("/", response_model=DetallesProductosResponse)
def create_detalles_productos(detalle: DetallesProductosCreate, db: Session = Depends(get_db)):

    producto = db.query(Producto).filter(Producto.id == detalle.producto_id).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    valor_unitario = producto.precio
    valor_total = valor_unitario * detalle.cantidad

    factura = db.query(Factura).filter(Factura.nro_fac == detalle.factura_id).first()
    if not factura:
        raise HTTPException(status_code=404, detail="Factura no encontrada")

    if factura.val_tot_fac is None:
        factura.val_tot_fac = 0
    factura.val_tot_fac += valor_total

    db_detalle = DetallesProductos(
        cantidad=detalle.cantidad,
        valor_unitario_prod=valor_unitario,
        valor_total_prod=valor_total,
        factura_id=detalle.factura_id,
        producto_id=detalle.producto_id
    )

    db.add(db_detalle)
    db.commit()
    db.refresh(db_detalle)
    db.refresh(factura)

    return db_detalle

@router.get("/", response_model=List[DetallesProductosResponse])
def read_detalles_productos(db: Session = Depends(get_db)):
    detalles = db.query(DetallesProductos).all()
    return detalles

@router.get("/{detalle_id}", response_model=DetallesProductosResponse)
def read_detalle_producto(detalle_id: int, db: Session = Depends(get_db)):
    db_detalle = db.query(DetallesProductos).filter(DetallesProductos.id == detalle_id).first()
    if db_detalle is None:
        raise HTTPException(status_code=404, detail="Detalle de producto no encontrado")
    return db_detalle

@router.put("/{detalle_id}", response_model=DetallesProductosResponse)
def update_detalle_producto(detalle_id: int, detalle: DetallesProductosCreate, db: Session = Depends(get_db)):
    db_detalle = db.query(DetallesProductos).filter(DetallesProductos.id == detalle_id).first()
    if db_detalle is None:
        raise HTTPException(status_code=404, detail="Detalle de producto no encontrado")
    
    producto = db.query(Producto).filter(Producto.id == detalle.producto_id).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    factura = db.query(Factura).filter(Factura.nro_fac == detalle.factura_id).first()
    if not factura:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    
    if factura.val_tot_fac is not None:
        factura.val_tot_fac -= db_detalle.valor_total_prod
    
    valor_unitario = producto.precio
    valor_total = valor_unitario * detalle.cantidad
    
    if factura.val_tot_fac is None:
        factura.val_tot_fac = 0
    factura.val_tot_fac += valor_total
    
    db_detalle.cantidad = detalle.cantidad
    db_detalle.valor_unitario_prod = valor_unitario
    db_detalle.valor_total_prod = valor_total
    db_detalle.producto_id = detalle.producto_id
    db_detalle.factura_id = detalle.factura_id
    
    db.commit()
    db.refresh(db_detalle)
    db.refresh(factura)
    return db_detalle

@router.delete("/{detalle_id}", response_model=dict)
def delete_detalle_producto(detalle_id: int, db: Session = Depends(get_db)):
    db_detalle = db.query(DetallesProductos).filter(DetallesProductos.id == detalle_id).first()
    if db_detalle is None:
        raise HTTPException(status_code=404, detail="Detalle de producto no encontrado")
    
    factura = db.query(Factura).filter(Factura.nro_fac == db_detalle.factura_id).first()
    if factura and factura.val_tot_fac is not None:
        factura.val_tot_fac -= db_detalle.valor_total_prod
    
    db.delete(db_detalle)
    db.commit()
    return {"mensaje": "Detalle de producto eliminado correctamente", "id": detalle_id}
