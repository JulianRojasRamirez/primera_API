from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Producto, DetallesProductos
from schemas import ProductoCreate, ProductResponse

router = APIRouter(prefix="/productos", tags=["productos"])

@router.post("/", response_model=ProductResponse)
def create_producto(producto: ProductoCreate, db: Session = Depends(get_db)):
    db_producto = Producto(
        nombre=producto.nombre,
        precio=producto.precio
    )
    
    db.add(db_producto)
    db.commit()
    db.refresh(db_producto)
    return ProductResponse(
        id=db_producto.id, 
        nombre=db_producto.nombre, 
        precio=db_producto.precio, 
    )


@router.get("/", response_model=List[ProductResponse])
def read_productos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    productos = db.query(Producto).offset(skip).limit(limit).all()
    
    response_list = [
        ProductResponse(
            id=p.id, 
            nombre=p.nombre, 
            precio=p.precio, 
        ) 
        for p in productos
    ]
    return response_list

@router.get("/{producto_id}", response_model=ProductResponse)
def read_producto(producto_id: int, db: Session = Depends(get_db)):
    db_producto = db.query(Producto).filter(Producto.id == producto_id).first()
    if db_producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    return ProductResponse(
        id=db_producto.id, 
        nombre=db_producto.nombre, 
        precio=db_producto.precio, 
    )


@router.put("/{producto_id}", response_model=ProductResponse)
def update_producto(producto_id: int, producto: ProductoCreate, db: Session = Depends(get_db)):
    db_producto = db.query(Producto).filter(Producto.id == producto_id).first()
    if db_producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    db_producto.nombre = producto.nombre
    db_producto.precio = producto.precio
    
    db.commit()
    db.refresh(db_producto)
    
    return ProductResponse(
        id=db_producto.id, 
        nombre=db_producto.nombre, 
        precio=db_producto.precio, 
    )

@router.delete("/{producto_id}", response_model=dict)
def delete_producto(producto_id: int, db: Session = Depends(get_db)):
    db_producto = db.query(Producto).filter(Producto.id == producto_id).first()
    if db_producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    if db.query(DetallesProductos).filter(DetallesProductos.producto_id == producto_id).first():
        raise HTTPException(status_code=400, detail="No se puede eliminar el producto porque está asociado a detalles de factura")
    
    db.delete(db_producto)
    db.commit()
    return {"mensaje": "Producto eliminado correctamente", "id": producto_id}