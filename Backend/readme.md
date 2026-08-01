#Instalar entorno virtual
 sudo apt update && sudo apt install python3-venv -y

#Crear entorno virtual
python3 -m venv .venv

#Activar entorno virtual
source .venv/bin/activate

#Instalar FastAPI
pip install "fastapi[standard]"

#Encender servidor fastApi
fastapi dev main.py

#Desactivar el entorno virtual
deactivate


#instalar sqlmodel (traductor de python a sql y viceversa)
pip install sqlmodel
