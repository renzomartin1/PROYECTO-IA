from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import SQLModel, Field, Session, create_engine, select
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

#----------------------------------------------------------------------------------------------------------------------------------------------
app = FastAPI(title="Mis documentos PDFs")
#----------------------------------------------------------------------------------------------------------------------------------------------

#----------------------------------------------------------- INICIO PERMISOS Y ACCESOS---------------------------------------------------------
# ESTO ES CLAVE: Le damos permiso a tu HTML local para que pueda "pegarle" al backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite que cualquier frontend se conecte por ahora
    allow_origin_regex=r".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
#----------------------------------------------------------- FIN PERMISOS Y ACCESOS-----------------------------------------------------------


# -----------------------------------------------------------CONFIGURACIÓN DE SQLITE----------------------------------------------------------
# Creará un archivo llamado 'database.db' en la raíz de tu proyecto
DATABASE_URL = "sqlite:///database.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Función para conectar/desconectar de la base de datos limpiamente
def get_session():
    with Session(engine) as session:
        yield session

# Crear el archivo de la base de datos y sus tablas al arrancar el servidor
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
# ----------------------------------------------------------FIN CONFIGURACIÓN DE SQLITE------------------------------------------------------


#--------------------------------------------------------INICIO MODELOS------------------------------------------------------------------------
"""Esquema para recibir los datos desde el Frontend (Payload HTTP)"""
class RamaCreate(SQLModel):
    nombre: str
    archivos: List[str] = []
#---------------------------------------------------------------------------------------------------------------------------------------------
"""Modelo para la Base de Datos. Hereda del base (RamaCreate) y gestiona la persistencia en la BD."""
class Rama(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    # Guardamos los archivos como un texto (Ej: "foto.png,diseño.pdf")
    archivos_raw: str = Field(default="", alias="archivos_string")
    # Propiedad dinámica para que tu Frontend siga recibiendo un Array/Lista []
    @property
    def lista_archivos(self) -> List[str]:
        if not self.archivos_raw:
            return []
        return [a.strip() for a in self.archivos_raw.split(",") if a.strip()]
#----------------------------------------------------------FIN MODELOS------------------------------------------------------------------------


#------------------------------------------------------------INICIO ENDPOINTS----------------------------------------------------------------
@app.get("/")
def read_root():
    return {"Hello": "World"}
#--------------------------------------------------------------------------------------------------------------------------------------------
"""Todas las ramas de la base de datos: [Rama(id=1, nombre='Personal', archivos_raw='foto.png,archivo.pdf,documento.exel'), Rama(...)]"""
@app.get("/ramas")
def obtener_ramas(session: Session = Depends(get_session)):
    
    try:
    # Traemos todas las filas de la tabla Rama
        ramas_db = session.exec(select(Rama)).all()   #ramas_db = [Rama(id=1, nombre='Personal', archivos_raw='foto.png,archivo.pdf,documento.exel')]
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error interno del servidor")
    # Formateamos la respuesta para que el Frontend reciba exactamente lo que espera (JSON)
    respuesta_frontend = []
    for r in ramas_db:
        respuesta_frontend.append({
            "id": r.id,
            "nombre": r.nombre,
            "archivos": r.lista_archivos # Aquí se ejecuta la conversión a lista []
        })
    return respuesta_frontend
#---------------------------------------------------------------------------------------------------------------------------------------------
@app.get("/ramas/por/id/{id_rama}")
def obtener_rama_por_id(id_rama:int, session: Session = Depends(get_session)):  
    try:
        rama = session.get(Rama, id_rama) #El metodo get es solo para clave primaria, no funciona si quisiera hacer get(Rama,nombre_rama)
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        return rama
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
#---------------------------------------------------------------------------------------------------------------------------------------------
@app.get("/ramas/por/nombre/{nombre_rama}")
def obtener_rama_por_nombre(nombre_rama:str, session: Session = Depends(get_session)):
    try:
        #Creamos la consulta para filtrar por el campo "nombre"
        consulta = select(Rama).where(Rama.nombre == nombre_rama) 
        rama = session.exec(consulta).first() # El primero que encuentra
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    if not rama:
        raise HTTPException(status_code=404, detail="Rama no encontrada")

    respuesta = {
        "id": rama.id,
        "nombre": rama.nombre,
        "archivos": rama.lista_archivos

    }
    return respuesta
    
#---------------------------------------------------------------------------------------------------------------------------------------------
"""Automaticamente se convierte el dato recibido, enviado por el frontend -> 
'{"nombre": "Fulano", "archivos": ["archivo1.pdf, archivo2.pdf"]}' siguiendo el esquema RamaCreate """
@app.post("/ramas")
def crear_rama(rama_data: RamaCreate, session: Session = Depends(get_session)):
    try:
        # Convertimos la lista de archivos ["a", "b"] en un string "a,b" para la base de datos.
        archivos_string = ",".join(rama_data.archivos)
        # Creamos la entidad SQLModel usando los datos validados
        nueva_rama = Rama(nombre=rama_data.nombre, archivos_raw=archivos_string)
        # Guardamos en SQLite
        session.add(nueva_rama)
        session.commit()
        session.refresh(nueva_rama)
        
        return {"status": "ok", "id": nueva_rama.id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
#------------------------------------------------------------ FIN ENDPOINTS----------------------------------------------------------