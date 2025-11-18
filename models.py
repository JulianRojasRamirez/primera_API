from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base

class Producto(Base):
    __tablename__ = "productos"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, index=True)
    precio = Column(Float, index=True)
    detalles = relationship("DetallesProductos", back_populates="producto")


class Cliente(Base):
    __tablename__ = "clientes"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, index=True)
    telefono = Column(String, unique=True, index=True)
    direccion = Column(String, index=True)
    numero_compra = Column(Integer, index=True)
    facturas = relationship("Factura", back_populates="cliente")


class Factura(Base):
    __tablename__ = "facturas"

    nro_fac = Column(Integer, primary_key=True, index=True)
    val_tot_fac = Column(Float, index=True)
    fecha_fac = Column(DateTime, index=True)
    id_cliente = Column(Integer, ForeignKey("clientes.id"))
    cliente = relationship("Cliente", back_populates="facturas")
    detalle = relationship("DetallesProductos", back_populates="factura")


class DetallesProductos(Base):
    __tablename__ = "detalles_productos"

    id = Column(Integer, primary_key=True, index=True)
    cantidad = Column(Integer)
    valor_unitario_prod = Column(Float)
    valor_total_prod = Column(Float)
    factura_id = Column(Integer, ForeignKey("facturas.nro_fac"))
    producto_id = Column(Integer, ForeignKey("productos.id"))
    factura = relationship("Factura", back_populates="detalle")
    producto = relationship("Producto", back_populates="detalles")
