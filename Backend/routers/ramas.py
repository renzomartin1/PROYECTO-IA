# Endpoints FastAPI

from fastapi import APIRouter, Depends, UploadFile, File
from typing import List
from sqlmodel import Session
from database.connection import get_session
from services.gestor_ramas import GestorRamas
from providers.local import DriveLocal
from models.rama import Rama, RamaRead, RamaCreate, ArchivoRead

router = APIRouter(prefix="/ramas", tags=["Ramas"])

def get_proveedor():
    return DriveLocal()

def get_gestor(session: Session = Depends(get_session), proveedor = Depends(get_proveedor)):
    return GestorRamas(session, proveedor)

#-----------------------------------------------------------------------------------------------------------------------------------------------
@router.get("/",response_model=List[RamaRead])
def obtener_ramas(gestor: GestorRamas = Depends(get_gestor)):
   return gestor.obtener_todas_las_ramas()

@router.get("/por/id/{id_rama}",response_model=RamaRead)
def obtener_rama_por_id(id_rama:int, gestor: GestorRamas = Depends(get_gestor)):  
    return gestor.obtener_rama_por_id(id_rama)

@router.get("/por/nombre/{nombre_rama}",response_model=RamaRead)
def obtener_rama_por_nombre(nombre_rama:str, gestor: GestorRamas = Depends(get_gestor)):
    return gestor.obtener_rama_por_nombre(nombre_rama)   

@router.post("/")
def crear_rama(rama:RamaCreate, gestor: GestorRamas = Depends(get_gestor)):
    return gestor.crear_rama(rama)

@router.delete("/eliminar/por/id/{id_rama}")
def eliminar_rama_por_id(id_rama: int, gestor: GestorRamas = Depends(get_gestor)):
    return gestor.eliminar_rama_por_id(id_rama)

@router.delete("/eliminar/por/nombre/{nombre_rama}")
def eliminar_rama_por_nombre(nombre_rama: str, gestor: GestorRamas = Depends(get_gestor)):
    return gestor.eliminar_rama_por_nombre(nombre_rama)

#-----------------------------------------------------------------------------------------------------------------------------------------------
@router.get("/archivo/por/id/{id_archivo}",response_model=ArchivoRead)
def obtener_archivo_por_id(id_archivo:str, gestor: GestorRamas = Depends(get_gestor)):
    return gestor.obtener_archivo_por_id(id_archivo)

@router.get("/archivo/por/nombre/{nombre_rama}/{nombre_archivo}", response_model=ArchivoRead)
def obtener_archivo_por_nombre(nombre_rama:str,nombre_archivo:str, gestor: GestorRamas = Depends(get_gestor)):
    return gestor.obtener_archivo_por_nombre(nombre_rama,nombre_archivo)

@router.post("/crear/archivo/{nombre_rama}")
def crear_archivo(nombre_rama: str, archivo: UploadFile = File(...), gestor: GestorRamas = Depends(get_gestor)):
    return gestor.crear_archivo(nombre_rama, archivo)

@router.delete("/eliminar/archivo/por/id/{id_archivo}")
def eliminar_archivo_por_id(id_archivo:str, gestor: GestorRamas = Depends(get_gestor)):
   return gestor.eliminar_archivo_por_id(id_archivo)

@router.delete("/eliminar/archivo/por/nombre/{nombre_rama}/{nombre_archivo}")
def eliminar_archivo_por_nombre(nombre_rama: str, nombre_archivo: str, gestor: GestorRamas = Depends(get_gestor)):
    return gestor.eliminar_archivo_por_nombre(nombre_rama, nombre_archivo)

 #def obtener_archivo_por_nombre()
