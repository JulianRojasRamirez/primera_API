from pydantic import BaseModel
from datetime import datetime

class ProductoCreate(BaseModel):
    nombre: str
    precio: float


class ProductResponse(BaseModel):
    id: int
    nombre: str
    precio: float
    
    class Config:
        orm_mode = True


class ClienteCreate(BaseModel):
    nombre: str
    telefono: str
    direccion: str


class ClienteResponse(BaseModel):
    id: int
    nombre: str
    telefono: str
    direccion: str
    numero_compra: int

    class Config:
        orm_mode = True


class FacturaCreate(BaseModel):
    fecha_fac: datetime
    id_cliente: int


class FacturaResponse(BaseModel):
    nro_fac: int
    val_tot_fac: float | None
    fecha_fac: datetime  
    id_cliente: int

    class Config:
        orm_mode = True


class DetallesProductosCreate(BaseModel):
    cantidad: int
    factura_id: int
    producto_id: int


class DetallesProductosResponse(BaseModel):
    id: int
    cantidad: int
    valor_unitario_prod: float
    valor_total_prod: float
    factura_id: int | None
    producto_id: int | None
    
    class Config:
        orm_mode = True
