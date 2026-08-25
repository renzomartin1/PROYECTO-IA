from abc import ABC, abstractmethod
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import SQLModel, Field, Session, create_engine, select, JSON
from typing import List, Optional, Union
import os
import shutil
from fastapi import File, UploadFile
from fastapi.staticfiles import StaticFiles

#----------------------------------------------------------------------------------------------------------------------------------------------
app = FastAPI(title="Mis documentos PDFs")

# Crear carpeta física de almacenamiento si no existe
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Permitir que los archivos guardados sean accesibles desde la URL http://127.0.0.1:8000/static/nombre_archivo.pdf
app.mount("/static", StaticFiles(directory=UPLOAD_DIR), name="static")
#----------------------------------------------------------------------------------------------------------------------------------------------
#----------------------------------------------------------- INICIO PERMISOS Y ACCESOS---------------------------------------------------------
# ESTO ES CLAVE: Le damos permiso a tu HTML local para que pueda "pegarle" al backend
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
# ----------------------------------------------------------FIN CONFIGURACIÓN DE SQLITE--------------------------------------------------------

#--------------------------------------------------------INICIO MODELOS------------------------------------------------------------------------
# Esquema simple para cada archivo
class Archivo(SQLModel):
    id: Optional[str] = None
    nombre:str
    url_descarga: Optional[str] = None
#---------------------------------------------------------------------------------------------------------------------------------------------
#Modelo para la Base de Datos. Gestiona la persistencia en la BD.
class Rama(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre:str
    # Le dices explícitamente a Pydantic que acepte tanto la clase como el dict de SQLite
    archivos: List[dict] = Field(default_factory=list, sa_type=JSON)
#----------------------------------------------------------FIN MODELOS------------------------------------------------------------------------

#------------------------------------------------------------INICIO CLASES ABSTRACTAS-----------------------------------------------------------
class UnidadProveedora(ABC):
    @abstractmethod
    def obtener_todas_las_ramas(self) -> List[Rama]:
        pass
    @abstractmethod
    def obtener_rama_por_nombre(self,nombre:str) -> Optional[Rama]:
        pass
    @abstractmethod
    def crear_rama(self,rama:Rama):
        pass
    @abstractmethod
    def crear_archivo(self,nombre_rama:str,archivo:UploadFile):
        pass
    @abstractmethod
    def obtener_rama_por_id(self,id_rama:int) -> Optional[Rama]:
        pass
    @abstractmethod
    def eliminar_rama_por_id(self,id_rama:int):
        pass
    @abstractmethod
    def eliminar_rama_por_nombre(self,nombre_rama:str):
        pass
    @abstractmethod
    def eliminar_archivo_por_nombre(self,nombre_rama:str,nombre_archivo:str):
        pass
#-------------------------------------------------------------FIN CLASES ABSTRACTAS-------------------------------------------------------------

#-------------------------------------------------------------INICIO CLASE PARA PROVEEDOR LOCAL ------------------------------------------------
class DriveLocal(UnidadProveedora):
    def __init__(self, session: Session):
        self.session = session
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def obtener_todas_las_ramas(self) -> List[Rama]:
        # Traemos todas las filas de la tabla Rama
        ramas = self.session.exec(select(Rama)).all()   #ramas = [Rama(id=1, nombre='Personal', archivos=[{foto.png,archivo.pdf,documento.exel},{..}])]
        return ramas
    #-------------------------------------------------------------------------------------------------------------------------------------------- 
    def obtener_rama_por_nombre(self, nombre_rama:str) -> Optional[Rama]:
        #Creamos la consulta para filtrar por el campo "nombre"
        consulta = select(Rama).where(Rama.nombre == nombre_rama) 
        rama = self.session.exec(consulta).first() # El primero que encuentra
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        return rama
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def obtener_rama_por_id(self,id_rama:int) -> Optional[Rama]:
        rama = self.session.get(Rama, id_rama) #El metodo get es solo para clave primaria, no funciona si quisiera hacer get(Rama,nombre_rama)
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        return rama
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def crear_rama(self, rama:Rama):
        #Validamos que no exista una rama con el mismo nombre
        rama_existente = self.session.exec(select(Rama).where(Rama.nombre == rama.nombre)).first()
        if rama_existente:
            raise HTTPException(status_code=400, detail=f"Ya existe una rama llamada '{rama.nombre}'")

        try:
            self.session.add(rama)
            self.session.commit()
            self.session.refresh(rama)
            return {"ok":True, "nombre":rama.nombre}
        except Exception as e:
            self.session.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    #---------------------------------------------------------------------------------------------------------------------------------------------
    def crear_archivo(self,nombre_rama:str,archivo:UploadFile):
        consulta = select(Rama).where(Rama.nombre == nombre_rama)
        rama = self.session.exec(consulta).first()
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")

        #Limpiamos los espacios del nombre del archivo para la URL y el disco
        nombre_limpio = archivo.filename.replace(" ", "_")
        #Definimos la ruta física donde se guardará el archivo en el servidor
        ruta_archivo_disco = os.path.join(UPLOAD_DIR, nombre_limpio)

        try:
            #Escribimos los bytes reales en el disco duro
            with open(ruta_archivo_disco, "wb") as buffer:
                shutil.copyfileobj(archivo.file, buffer)

            #Armamos el objeto con metadata y la URL donde se puede ver/descargar
            url_publica = f"http://127.0.0.1:8000/static/{nombre_limpio}"
            nuevo_archivo = Archivo(
                nombre=archivo.filename,
                url_descarga=url_publica
            )

            archivos_actuales = list(rama.archivos)
            archivos_actuales.append(nuevo_archivo.model_dump(mode="json"))
            rama.archivos = archivos_actuales

            self.session.add(rama)
            self.session.commit()
            self.session.refresh(rama)

            return {"ok":True, "url":url_publica}
        except Exception as e:
            self.session.rollback() # Buena práctica: revertir cambios si falla la BD
            raise HTTPException(status_code=400, detail=str(e))
    #------------------------------------------------------------------------------------------------------------------------------------------
    def eliminar_rama_por_id(self, id_rama:int):
        rama = self.session.get(Rama, id_rama)
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        try:
            self.session.delete(rama)
            self.session.commit()    
            return {"ok":True}
        except Exception as e:
            self.session.rollback() # Buena práctica: revertir cambios si falla la BD
            raise HTTPException(status_code=400, detail=str(e)) 
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def eliminar_rama_por_nombre(self, nombre_rama:str):
        #creo la consulta
        consulta = select(Rama).where(Rama.nombre == nombre_rama)
        rama = self.session.exec(consulta).first()
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        try:
            self.session.delete(rama)
            self.session.commit()
            return {"ok":True}
        except Exception as e:
            self.session.rollback() # Buena práctica: revertir cambios si falla la BD
            raise HTTPException(status_code=400, detail=str(e))
    #-----------------------------------------------------------------------------------------------------------------------------------------
    def eliminar_archivo_por_nombre(self,nombre_rama:str,nombre_archivo:str):
        consulta = select(Rama).where(Rama.nombre == nombre_rama)
        rama = self.session.exec(consulta).first()
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        try:
            archivos_previos_contador = len(rama.archivos)
            nuevos_archivos = [arc for arc in rama.archivos if arc.get("nombre") != nombre_archivo]
            
            if len(nuevos_archivos) == archivos_previos_contador:
                raise HTTPException(status_code=404,detail="Archivo no encontrado")

            rama.archivos = nuevos_archivos
            self.session.add(rama)
            self.session.commit()
            self.session.refresh(rama)
            return {"ok":True}

        except Exception as e:
            self.session.rollback()
            raise HTTPException(status_code=400,detail=str(e))

#-------------------------------------------------------------FIN CLASE PARA PROVEEDOR LOCAL----------------------------------------------------

#------------------------------------------------------------INICIO ENDPOINTS-----------------------------------------------------------------
@app.get("/")
def read_root():
    return {"Hello": "World"}
#--------------------------------------------------------------------------------------------------------------------------------------------
#Todas las ramas de la base de datos: [Rama(id=1, nombre='Personal', archivos=[{'foto.png'},{'archivo.pdf'},{'documento.exel'}, {..}]), Rama(...)]
#Trae 'archivos' como una lista de diccionarios
@app.get("/ramas",response_model=List[Rama])
def obtener_ramas(session: Session = Depends(get_session)):
   drive = DriveLocal(session)
   return drive.obtener_todas_las_ramas()
#---------------------------------------------------------------------------------------------------------------------------------------------
@app.get("/ramas/por/id/{id_rama}")
def obtener_rama_por_id(id_rama:int, session: Session = Depends(get_session)):  
    drive = DriveLocal(session)
    return drive.obtener_rama_por_id(id_rama)
#---------------------------------------------------------------------------------------------------------------------------------------------
@app.get("/ramas/por/nombre/{nombre_rama}")
def obtener_rama_por_nombre(nombre_rama:str, session: Session = Depends(get_session)):
    drive = DriveLocal(session)
    return drive.obtener_rama_por_nombre(nombre_rama)   
#---------------------------------------------------------------------------------------------------------------------------------------------
#Se usa para crear una Carpeta (Rama)
@app.post("/ramas")
def crear_rama(rama:Rama, session: Session = Depends(get_session)):
    drive = DriveLocal(session)
    return drive.crear_rama(rama)
#----------------------------------------------------------------------------------------------------------------------------------------------
#Se usa para crear un archivo
@app.post("/ramas/crear/archivo/{nombre_rama}")
def crear_archivo(nombre_rama:str,archivo:UploadFile = File(...), session: Session = Depends(get_session)):
    drive = DriveLocal(session)
    return drive.crear_archivo(nombre_rama,archivo)
#----------------------------------------------------------------------------------------------------------------------------------------------
@app.delete("/ramas/eliminar/por/id/{id_rama}")
def eliminar_rama_por_id(id_rama:int, session: Session = Depends(get_session)):
    drive = DriveLocal(session)
    return drive.eliminar_rama_por_id(id_rama)
#----------------------------------------------------------------------------------------------------------------------------------------------
@app.delete("/ramas/eliminar/rama/por/nombre/{nombre_rama}")
def eliminar_rama_por_nombre(nombre_rama:str, session: Session = Depends(get_session)):
    drive = DriveLocal(session)
    return drive.eliminar_rama_por_nombre(nombre_rama)
#----------------------------------------------------------------------------------------------------------------------------------------------
@app.delete("/ramas/eliminar/archivo/por/nombre/{nombre_rama}/{nombre_archivo}")
def eliminar_archivo_por_nombre(nombre_rama:str,nombre_archivo:str, session: Session = Depends(get_session)):
    drive = DriveLocal(session)
    return drive.eliminar_archivo_por_nombre(nombre_rama,nombre_archivo)
#------------------------------------------------------------ FIN ENDPOINTS--------------------------------------------------------------------