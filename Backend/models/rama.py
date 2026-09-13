#modelo de SQLModel / SQLAlchemy de Rama

from sqlmodel import SQLModel, Field, JSON, Relationship
from typing import List, Optional

class Archivo(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    nombre: str
    origen: Optional[str] = None
    url_descarga: Optional[str] = None
    
    rama_id: Optional[int] = Field(default=None, foreign_key="rama.id")
    rama: Optional["Rama"] = Relationship(back_populates="archivos")


class Rama(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    folder_id: Optional[str] = None
    
    archivos: List[Archivo] = Relationship(back_populates="rama")


# ==========================================
#  ESQUEMAS PARA LA RESPUESTA API (DTOs)
# ==========================================

class ArchivoRead(SQLModel):
    id: str
    nombre: str
    origen: Optional[str] = None
    url_descarga: Optional[str] = None
    rama_id: Optional[int] = None


class RamaRead(SQLModel):
    id: int
    nombre: str
    folder_id: Optional[str] = None
    archivos: List[ArchivoRead] = []

class RamaCreate(SQLModel):
    nombre: str