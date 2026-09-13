# Lógica de negocio (GestorRamas)

from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from typing import List, Optional, Any
from fastapi import HTTPException, UploadFile
from models.rama import Rama, RamaCreate, RamaRead, Archivo
from providers.base import UnidadProveedora

class GestorRamas:
    def __init__(self, session: Session, proveedor: Optional[UnidadProveedora] = None):
        self.session = session
        self.proveedor = proveedor
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def obtener_todas_las_ramas(self) -> List[Rama]:
        # Traemos todas las filas de la tabla Rama
        consulta = select(Rama).options(selectinload(Rama.archivos))
        return self.session.exec(consulta).all()
    #-------------------------------------------------------------------------------------------------------------------------------------------- 
    def obtener_rama_por_id(self,id_rama:int) -> Optional[Rama]:
        consulta = select(Rama).where(Rama.id == id_rama).options(selectinload(Rama.archivos))
        rama = self.session.exec(consulta).first()
    
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        return rama
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def obtener_rama_por_nombre(self, nombre_rama:str) -> Optional[Rama]:
        consulta = select(Rama).where(Rama.nombre == nombre_rama).options(selectinload(Rama.archivos))
        rama = self.session.exec(consulta).first()
    
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        return rama
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def crear_rama(self, rama:RamaCreate) -> dict[str,Any]:
        #Validamos que no exista una rama con el mismo nombre
        rama_existente = self.session.exec(select(Rama).where(Rama.nombre == rama.nombre)).first()
        if rama_existente:
            raise HTTPException(status_code=400, detail=f"Ya existe una rama llamada '{rama.nombre}'")

        try:
            # El proveedor crea la carpeta (sea en disco o en la API de Google)
            folder_id = self.proveedor.crear_rama(rama.nombre)
           
            nueva_rama = Rama(
                nombre=rama.nombre,
                folder_id=folder_id
            )

            self.session.add(nueva_rama)
            self.session.commit()
            self.session.refresh(nueva_rama)
            return {"ok":True, "nombre":rama.nombre}
        except Exception as e:
            self.session.rollback()

            raise HTTPException(status_code=400, detail=str(e))
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def eliminar_rama_por_id(self, id_rama:int) -> dict[str,Any]:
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
    def eliminar_rama_por_nombre(self, nombre_rama:str) -> dict[str,Any]:
        #creo la consulta
        consulta = select(Rama).where(Rama.nombre == nombre_rama)
        rama = self.session.exec(consulta).first()
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        try:
            self.proveedor.eliminar_rama(rama.folder_id)
            self.session.delete(rama)
            self.session.commit()
            
            return {"ok":True}
        except Exception as e:
            self.session.rollback() # Buena práctica: revertir cambios si falla la BD
            raise HTTPException(status_code=400, detail=str(e))
    #-------------------------------------------------------------------------------------------------------------------------------------------
    
    #---------------------------------------------------------------------------------------------------------------------------------------------
    def obtener_archivo_por_id(self,id_archivo) -> Optional[Archivo]:
        consulta = select(Archivo).where(Archivo.id == id_archivo)
        archivo = self.session.exec(consulta).first()

        if not archivo:
            raise HTTPException(status_code=404, detail="Archivo no encontrado")
        
        return archivo
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def obtener_archivo_por_nombre(self,nombre_rama:str,nombre_archivo:str) -> Optional[Archivo]:
        consulta = select(Rama).where(Rama.nombre == nombre_rama)
        rama = self.session.exec(consulta).first()

        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")

        consulta_archivo = select(Archivo).where(Archivo.rama_id == rama.id,Archivo.nombre == nombre_archivo)
        archivo = self.session.exec(consulta_archivo).first()

        if not archivo:
            raise HTTPException(status_code=404,detail="Archivo no encontrado")
        
        return archivo
        
        
    #-------------------------------------------------------------------------------------------------------------------------------------------
    def crear_archivo(self,nombre_rama:str,archivo:UploadFile) -> dict[str,Any]:
        consulta = select(Rama).where(Rama.nombre == nombre_rama)
        rama = self.session.exec(consulta).first()
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")

        try:
            url_publica, origen, id_archivo = self.proveedor.crear_archivo(archivo,archivo.filename, rama.folder_id)

            nuevo_archivo = Archivo(
                id = id_archivo,
                nombre=archivo.filename,
                rama_id=rama.id,
                origen=origen,
                url_descarga=url_publica
            )
            
            self.session.add(nuevo_archivo)
            self.session.commit()
            self.session.refresh(nuevo_archivo)

            return {"ok":True, "url":url_publica}
        except Exception as e:
            self.session.rollback() # Buena práctica: revertir cambios si falla la BD
            raise HTTPException(status_code=400, detail=str(e)) 
    #------------------------------------------------------------------------------------------------------------------------------------------ 
    def eliminar_archivo_por_id(self,id_archivo:str) -> dict[str,Any]:
        consulta = select(Archivo).where(Archivo.id == id_archivo)
        archivo = self.session.exec(consulta).first()
        if not archivo:
            raise HTTPException(status_code=404, detail=f"No se encontró el archivo con ID '{id_archivo}'")

        try:
            self.proveedor.eliminar_archivo(archivo.id,archivo.nombre)

            self.session.delete(archivo)
            self.session.commit()
          
            return {"ok":True}
        except Exception as e:
            self.session.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    #-----------------------------------------------------------------------------------------------------------------------------------------
    def eliminar_archivo_por_nombre(self,nombre_rama:str,nombre_archivo:str) ->dict[str,Any]:
        consulta = select(Rama).where(Rama.nombre == nombre_rama)
        rama = self.session.exec(consulta).first()
        if not rama:
            raise HTTPException(status_code=404, detail="Rama no encontrada")
        
        consulta_archivo = select(Archivo).where(Archivo.rama_id == rama.id,Archivo.nombre == nombre_archivo)
        archivo = self.session.exec(consulta_archivo).first()

        if not archivo:
            raise HTTPException(
                status_code=404, detail=f"No se encontró el archivo '{nombre_archivo}' en la rama '{nombre_rama}'")
        
        try:
            self.proveedor.eliminar_archivo(archivo.id,archivo.nombre)

            self.session.delete(archivo)
            self.session.commit()
           
            return {"ok":True}

        except Exception as e:
            self.session.rollback()
            raise HTTPException(status_code=400,detail=str(e))
    
    