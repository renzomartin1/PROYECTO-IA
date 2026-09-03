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

import uuid

PROVEEDOR_ALMACENAMIENTO = "LOCAL"  # Puede venir de os.getenv("STORAGE_PROVIDER", "LOCAL")

#----------------------------------------------------------------CONFIGURACION FASTAPI-----------------------------------------------------------
app = FastAPI(title="Mis documentos PDFs")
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
#------------------------------------------------------------------FIN CONFIGURACION FASTAPI-----------------------------------------------------

#---------------------------------------------------------------CONFIGURACION ALMACENAMIENTO FISICO----------------------------------------------
# Crear carpeta física de almacenamiento si no existe
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
# Permitir que los archivos guardados sean accesibles desde la URL http://127.0.0.1:8000/static/nombre_archivo.pdf
app.mount("/static", StaticFiles(directory=UPLOAD_DIR), name="static")
#-----------------------------------------------------------------FIN CONFIGURACION ALMACENAMIENTO FISICO----------------------------------------


# -----------------------------------------------------------CONFIGURACIÓN DE SQLITE-------------------------------------------------------------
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
    origen: Optional[str] = None
    url_descarga: Optional[str] = None
#---------------------------------------------------------------------------------------------------------------------------------------------
#Modelo para la Base de Datos. Gestiona la persistencia en la BD.
class Rama(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre:str
    # Se llena solo si el proveedor genera un ID remoto
    folder_id: Optional[str] = None  
    # Le dices explícitamente a Pydantic que acepte tanto la clase como el dict de SQLite
    archivos: List[dict] = Field(default_factory=list, sa_type=JSON)
#----------------------------------------------------------FIN MODELOS------------------------------------------------------------------------

#------------------------------------------------------------INICIO CLASES ABSTRACTAS-----------------------------------------------------------
class UnidadProveedora(ABC):
   # Método opcional (si un proveedor no lo necesita, simplemente no hace nada o devuelve None)
    @abstractmethod
    def crear_rama(self, nombre_rama: str) -> Optional[str]:
        """Crea una carpeta en el almacenamiento externo y devuelve su ID/Ruta si aplica."""
        return None
    
    @abstractmethod
    def subir_archivo(self,archivo:UploadFile,nombre_archivo:str, folder_id:Optional[str] = None) ->tuple[str,str]:
        pass

    @abstractmethod
    def eliminar_rama(self,folder_id: Optional[str] = None) ->bool:
        pass
    
    @abstractmethod
    def eliminar_archivo(self,nombre_archivo:str) -> bool:
        pass
    
#-------------------------------------------------------------FIN CLASES ABSTRACTAS-------------------------------------------------------------


#-------------------------------------------------------------CLASE PARA PROVEEDOR LOCAL--------------------------------------------------------

class DriveLocal(UnidadProveedora):
    def __init__(self, upload_dir: str = UPLOAD_DIR, base_url: str = "http://127.0.0.1:8000/static"):
        self.upload_dir = upload_dir
        self.base_url = base_url
        self.origen = "Local"
    #--------------------------------------------------------------------------------------------------------------------------------------------
    def crear_rama(self, nombre_rama: str) -> Optional[str]:
        # Si elegís mantener carpetas físicas en disco:
        #ruta_carpeta = os.path.join(self.upload_dir, nombre_carpeta)
        #os.makedirs(ruta_carpeta, exist_ok=True)
        return None  # En almacenamiento local no necesitamos un "folder_id" especial
    
    def eliminar_rama(self, folder_id:Optional[str] = None) -> bool:
        return True
    #--------------------------------------------------------------------------------------------------------------------------------------------
    def subir_archivo(self, archivo:UploadFile, nombre_archivo: str, folder_id: Optional[str] = None) -> tuple[str, str]:
        nombre_limpio = nombre_archivo.replace(" ", "_")
        ruta_archivo_disco = os.path.join(self.upload_dir, nombre_limpio)
        
        with open(ruta_archivo_disco, "wb") as buffer:
           shutil.copyfileobj(archivo.file, buffer)
        
        url_descarga = f"{self.base_url}/{nombre_limpio}"

        id_archivo = str(uuid.uuid4())
            
        return url_descarga, self.origen, id_archivo

    def eliminar_archivo(self, nombre_archivo: str) -> bool:
        nombre_limpio = nombre_archivo.replace(" ", "_")
        ruta = os.path.join(self.upload_dir, nombre_limpio)

        if os.path.exists(ruta):
            os.remove(ruta)
            return True
        return False
#--------------------------------------------------------------FIN CLASE PARA PROVEEDOR LOCAL---------------------------------------------------


#---------------------------------------------------------------FABRICA PROVEEDOR---------------------------------------------------------------
def obtener_proveedor_almacenamiento() -> UnidadProveedora:
    if PROVEEDOR_ALMACENAMIENTO == "LOCAL":
        return DriveLocal()
    elif PROVEEDOR_ALMACENAMIENTO == "GOOGLE_DRIVE":
        # Acá cargarías credenciales de service_account de Google
        # return GoogleDriveProvider(folder_id="TU_FOLDER_ID", credentials=creds)
        pass
    else:
        raise ValueError("Proveedor de almacenamiento no válido")
#----------------------------------------------------------------FIN FABRICA PROVEEDOR----------------------------------------------------------


#-------------------------------------------------------------INICIO CLASE GESTOR ------------------------------------------------
class GestorRamas:
    def __init__(self, session: Session, proveedor: Optional[UnidadProveedora] = None):
        self.session = session
        self.proveedor = proveedor
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def obtener_todas_las_ramas(self) -> List[Rama]:
        # Traemos todas las filas de la tabla Rama
        ramas = self.session.exec(select(Rama)).all()   #ramas = [Rama(id=1, nombre='Personal', archivos=[{foto.png,archivo.pdf,documento.exel},{..}])]
        return ramas
    #-------------------------------------------------------------------------------------------------------------------------------------------- 
    def obtener_rama_por_id(self,id_rama:int) -> Optional[Rama]:
        rama = self.session.get(Rama, id_rama) #El metodo get es solo para clave primaria, no funciona si quisiera hacer get(Rama,nombre_rama)
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        return rama
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def obtener_rama_por_nombre(self, nombre_rama:str) -> Optional[Rama]:
        #Creamos la consulta para filtrar por el campo "nombre"
        consulta = select(Rama).where(Rama.nombre == nombre_rama) 
        rama = self.session.exec(consulta).first() # El primero que encuentra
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

            # El proveedor crea la carpeta (sea en disco o en la API de Google)
            folder_id = self.proveedor.crear_rama(rama.nombre)

            # Guardar la Rama en la Base de Datos
            rama.folder_id = folder_id

            self.session.add(rama)
            self.session.commit()
            self.session.refresh(rama)
            return {"ok":True, "nombre":rama.nombre}
        except Exception as e:
            self.session.rollback()

            # LIMPIEZA DE SEGURIDAD (Rollback del Proveedor):
            # Si la BD falló pero la carpeta en la nube/disco sí se creó, la eliminamos para no dejar basura.
            """if folder_id:
                try:
                    self.proveedor.eliminar_carpeta(folder_id) #no tengo esta funcion
                except Exception:
                    pass  # Evitamos que falle el manejo de la excepción principa"""

            raise HTTPException(status_code=400, detail=str(e))
    #---------------------------------------------------------------------------------------------------------------------------------------------
    def crear_archivo(self,nombre_rama:str,archivo:UploadFile):
        consulta = select(Rama).where(Rama.nombre == nombre_rama)
        rama = self.session.exec(consulta).first()
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")

        try:
          
            url_publica, origen, id_archivo = self.proveedor.subir_archivo(archivo,archivo.filename, rama.folder_id)

            nuevo_archivo = Archivo(
                id = id_archivo,
                nombre=archivo.filename,
                origen=origen,
                url_descarga=url_publica
            )

            """
            #tambine podria hacer esto de abajo: pero no se si es mejor crear el objeto con pydantyc o directamemente objeto para no pasarlo a json
            datos_nuevo_archivo = {
                "id": str(uuid.uuid4()),  # 👈 Generamos un ID único para poder borrarlo después
                "nombre": archivo.filename,
                "origen": origen,
                "url_descarga": url_publica
            }
            # Reasignamos la lista para que SQLAlchemy detecte el cambio en el campo JSON
            archivos_actuales = list(rama.archivos or [])
            archivos_actuales.append(datos_nuevo_archivo)
            """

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
            # Llamamos al proveedor (sea Local o Drive)
            self.proveedor.eliminar_rama(rama.folder_id)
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
            self.proveedor.eliminar_rama(rama.folder_id)
            # Si la rama tiene un folder_id asignado (caso Google Drive),
            # se manda a borrar la carpeta con todo su contenido en la nube:
            #if getattr(rama, "folder_id", None):
                #self.proveedor.eliminar_carpeta(rama.folder_id)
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
            self.proveedor.eliminar_archivo(nombre_archivo)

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
    
#-------------------------------------------------------------FIN CLASE GESTOR----------------------------------------------------

#------------------------------------------------------------INICIO ENDPOINTS-----------------------------------------------------------------
@app.get("/")
def read_root():
    return {"Hello": "World"}
#--------------------------------------------------------------------------------------------------------------------------------------------
#Todas las ramas de la base de datos: [Rama(id=1, nombre='Personal', archivos=[{'foto.png'},{'archivo.pdf'},{'documento.exel'}, {..}]), Rama(...)]
#Trae 'archivos' como una lista de diccionarios

@app.get("/ramas",response_model=List[Rama])
def obtener_ramas(session: Session = Depends(get_session)):
   gestor = GestorRamas(session)
   return gestor.obtener_todas_las_ramas()
#---------------------------------------------------------------------------------------------------------------------------------------------

@app.get("/ramas/por/id/{id_rama}")
def obtener_rama_por_id(id_rama:int, session: Session = Depends(get_session)):  
    gestor = GestorRamas(session)
    return gestor.obtener_rama_por_id(id_rama)
#---------------------------------------------------------------------------------------------------------------------------------------------
@app.get("/ramas/por/nombre/{nombre_rama}")
def obtener_rama_por_nombre(nombre_rama:str, session: Session = Depends(get_session), proveedor: UnidadProveedora = Depends(obtener_proveedor_almacenamiento)):
    gestor = GestorRamas(session,proveedor)
    return gestor.obtener_rama_por_nombre(nombre_rama)   
#---------------------------------------------------------------------------------------------------------------------------------------------
#Se usa para crear una Carpeta (Rama)
@app.post("/ramas")
def crear_rama(rama:Rama, session: Session = Depends(get_session), proveedor: UnidadProveedora = Depends(obtener_proveedor_almacenamiento)):
    gestor = GestorRamas(session,proveedor)
    return gestor.crear_rama(rama)
#----------------------------------------------------------------------------------------------------------------------------------------------
#Se usa para crear un archivo
@app.post("/ramas/crear/archivo/{nombre_rama}")
def crear_archivo(nombre_rama:str,archivo:UploadFile = File(...), 
    session: Session = Depends(get_session),
    proveedor: UnidadProveedora = Depends(obtener_proveedor_almacenamiento)):

    gestor = GestorRamas(session,proveedor)
    return gestor.crear_archivo(nombre_rama,archivo)
#----------------------------------------------------------------------------------------------------------------------------------------------
@app.delete("/ramas/eliminar/por/id/{id_rama}")
def eliminar_rama_por_id(id_rama:int, session: Session = Depends(get_session), proveedor: UnidadProveedora = Depends(obtener_proveedor_almacenamiento)):
    gestor = GestorRamas(session, proveedor)
    return gestor.eliminar_rama_por_id(id_rama)
#----------------------------------------------------------------------------------------------------------------------------------------------
@app.delete("/ramas/eliminar/rama/por/nombre/{nombre_rama}")
def eliminar_rama_por_nombre(nombre_rama:str, session: Session = Depends(get_session), proveedor: UnidadProveedora = Depends(obtener_proveedor_almacenamiento)):
    gestor = GestorRamas(session,proveedor)
    return gestor.eliminar_rama_por_nombre(nombre_rama)
#----------------------------------------------------------------------------------------------------------------------------------------------
@app.delete("/ramas/eliminar/archivo/por/nombre/{nombre_rama}/{nombre_archivo}")
def eliminar_archivo_por_nombre(nombre_rama:str,nombre_archivo:str, 
    session: Session = Depends(get_session), proveedor: UnidadProveedora = Depends(obtener_proveedor_almacenamiento)):
    gestor = GestorRamas(session,proveedor)
    return gestor.eliminar_archivo_por_nombre(nombre_rama,nombre_archivo)
#------------------------------------------------------------ FIN ENDPOINTS--------------------------------------------------------------------