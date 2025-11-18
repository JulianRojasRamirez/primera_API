from fastapi import FastAPI
from database import engine, Base
from routes import productos, clientes, facturas, detalles_productos

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Almacen Reyes", version="1.0.0")

app.include_router(productos.router)
app.include_router(clientes.router)
app.include_router(facturas.router)
app.include_router(detalles_productos.router)