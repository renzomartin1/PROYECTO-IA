# Interfaz abstracta (UnidadProveedora)

from abc import ABC, abstractmethod
from typing import Optional, Tuple
from fastapi import UploadFile

class UnidadProveedora(ABC):
  
    @abstractmethod
    def crear_rama(self, nombre_rama: str) -> Optional[str]:
        """Crea una carpeta en el almacenamiento externo y devuelve su ID/Ruta si aplica."""
        pass
    
    @abstractmethod
    def crear_archivo(self,archivo:UploadFile,nombre_archivo:str, folder_id:Optional[str] = None) ->tuple[str,str,str]:
        """Retorna: (url_descarga, origen, id_archivo)"""
        pass

    @abstractmethod
    def eliminar_rama(self,folder_id: Optional[str] = None) ->bool:
        pass
    
    @abstractmethod
    def eliminar_archivo(self,id_archivo:str,nombre_archivo:str) -> bool:
        pass