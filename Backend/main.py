from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database.connection import crear_tablas_bd
from providers.local import DriveLocal
from routers import ramas

app = FastAPI(title="Mis documentos PDFs")

#Creamos las tablas antes de ejecutar cualquier ruta
@app.on_event("startup")
def on_startup():
    crear_tablas_bd()

#Obtenemos el proveedor local, para saber en que ruta se va montar el disco fisico
proveedor_local = DriveLocal()
#Le damos permiso al navegador para poder visualizar los archivos en el disco fisico
app.mount("/static", StaticFiles(directory=proveedor_local.upload_dir), name="static")
#Configuracion de sitios que tienen permiso de utilizar la API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5000",
        "http://localhost:5000"
    ],  # Permite que cualquier frontend se conecte por ahora
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
#Obtenemos los endpoints
app.include_router(ramas.router)

@app.get("/")
def read_root():
    return {"Hello": "World"}

