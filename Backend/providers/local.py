# Implementación DriveLocal
import os
import shutil
import uuid
from typing import Optional
from fastapi import UploadFile
from providers.base import UnidadProveedora

class DriveLocal(UnidadProveedora):
    def __init__(self, upload_dir: str = "uploads", base_url: str = "http://127.0.0.1:8000/static"):
        self.upload_dir = upload_dir
        self.base_url = base_url
        self.origen = "Local"
        os.makedirs(self.upload_dir, exist_ok=True)
    #--------------------------------------------------------------------------------------------------------------------------------------------
    def crear_rama(self, nombre_rama: str) -> Optional[str]:
        return None  # En almacenamiento local no necesitamos un "folder_id" especial
    
    def eliminar_rama(self, folder_id:Optional[str] = None) -> bool:
        return True
    #--------------------------------------------------------------------------------------------------------------------------------------------
    def crear_archivo(self, archivo:UploadFile, nombre_archivo: str, folder_id: Optional[str] = None) -> tuple[str,str,str]:
        nombre_limpio = nombre_archivo.replace(" ", "_")
        ruta_archivo_disco = os.path.join(self.upload_dir, nombre_limpio)
        
        with open(ruta_archivo_disco, "wb") as buffer:
           shutil.copyfileobj(archivo.file, buffer)
        
        url_descarga = f"{self.base_url}/{nombre_limpio}"

        id_archivo = str(uuid.uuid4())
            
        return url_descarga, self.origen, id_archivo

    def eliminar_archivo(self, id_archivo:str,nombre_archivo: str) -> bool:
        nombre_limpio = nombre_archivo.replace(" ", "_")
        ruta = os.path.join(self.upload_dir, nombre_limpio)

        if os.path.exists(ruta):
            os.remove(ruta)
            return True
        return False