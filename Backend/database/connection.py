#configuracion de motor sql y sesion
import os
from sqlmodel import SQLModel, Session, create_engine
from models.rama import Rama

DATABASE_URL = "sqlite:///database.db"

#connect_args es necesario únicamente para SQLite
#Permite que múltiples hilos compartan la misma conexión a la base de datos."
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

def crear_tablas_bd():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session