from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Cliente, Factura 
from schemas import ClienteCreate, ClienteResponse

router = APIRouter(prefix="/clientes", tags=["clientes"])

@router.post("/", response_model=ClienteResponse)
def create_cliente(cliente: ClienteCreate, db: Session = Depends(get_db)):
    db_cliente = Cliente(
        nombre=cliente.nombre,
        telefono=cliente.telefono,
        direccion=cliente.direccion,
        numero_compra=0
    )
    
    existing_client = db.query(Cliente).filter(Cliente.telefono == cliente.telefono).first()
    if existing_client:
        raise HTTPException(status_code=400, detail="El número de teléfono ya está registrado")

    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    return db_cliente

@router.get("/", response_model=List[ClienteResponse])
def read_clientes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    clientes = db.query(Cliente).offset(skip).limit(limit).all()
    return clientes

@router.get("/{cliente_id}", response_model=ClienteResponse)
def read_cliente(cliente_id: int, db: Session = Depends(get_db)):
    db_cliente = db.query(Cliente).filter(Cliente.id == cliente_id).first()
    if db_cliente is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return db_cliente

@router.put("/{cliente_id}", response_model=ClienteResponse)
def update_cliente(cliente_id: int, cliente: ClienteCreate, db: Session = Depends(get_db)):
    db_cliente = db.query(Cliente).filter(Cliente.id == cliente_id).first()
    if db_cliente is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    
    if db_cliente.telefono != cliente.telefono:
        existing_client = db.query(Cliente).filter(Cliente.telefono == cliente.telefono).first()
        if existing_client:
            raise HTTPException(status_code=400, detail="El número de teléfono ya está registrado en otro cliente")

    db_cliente.nombre = cliente.nombre
    db_cliente.telefono = cliente.telefono
    db_cliente.direccion = cliente.direccion

    db.commit()
    db.refresh(db_cliente)
    return db_cliente

@router.delete("/{cliente_id}", response_model=dict)
def delete_cliente(cliente_id: int, db: Session = Depends(get_db)):
    db_cliente = db.query(Cliente).filter(Cliente.id == cliente_id).first()
    if db_cliente is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    
    if db.query(Factura).filter(Factura.id_cliente == cliente_id).first():
        raise HTTPException(status_code=400, detail="No se puede eliminar el cliente porque tiene facturas asociadas")

    db.delete(db_cliente)
    db.commit()
    return {"mensaje": "Cliente eliminado correctamente", "id": cliente_id}