

#SINCRONIZACION DE ARCHIVOS DE GOOGLE DIRVE CON SQL
"""
from googleapiclient.discovery import build
from sqlmodel import Session, select
import os

def sincronizar_archivos_existentes_drive(session: Session, folder_id_drive: str, nombre_rama_destino: str, credentials):
    """
    #Lee los archivos que ya existían en una carpeta de Google Drive
    #y los registra en una Rama existente en la base de datos local.
    """
    # 1. Nos conectamos a la API de Google Drive
    service = build('drive', 'v3', credentials=credentials)

    # 2. Le pedimos a Google todos los archivos dentro de esa carpeta
    # 'webViewLink' o 'webContentLink' es la URL pública que devuelve Google
    query = f"'{folder_id_drive}' in parents and trashed = false"
    resultados = service.files().list(
        q=query, 
        fields="files(id, name, webViewLink, webContentLink)"
    ).execute()
    
    archivos_en_drive = resultados.get('files', [])

    # 3. Buscamos la Rama destino en nuestra Base de Datos
    consulta = select(Rama).where(Rama.nombre == nombre_rama_destino)
    rama = session.exec(consulta).first()

    if not rama:
        raise Exception(f"La rama '{nombre_rama_destino}' no existe en la base de datos")

    archivos_actuales_bd = list(rama.archivos)
    
    # Mantenemos un registro de los nombres que ya existen en la BD para evitar duplicados
    nombres_existentes = {arc.get("nombre") for arc in archivos_actuales_bd}

    nuevos_agregados = 0

    # 4. Iteramos sobre los archivos que ya existían en Google Drive
    for file in archivos_en_drive:
        nombre_archivo = file.get('name')
        # Si el archivo de Drive no estaba en la BD, lo agregamos
        if nombre_archivo not in nombres_existentes:
            
            # Usamos 'webViewLink' (para ver) o 'webContentLink' (para descarga directa)
            url_publica = file.get('webViewLink') or file.get('webContentLink')

            nuevo_archivo = Archivo(
                id=file.get('id'), # Usamos el propio ID único de Google Drive
                nombre=nombre_archivo,
                url_descarga=url_publica
            )

            archivos_actuales_bd.append(nuevo_archivo.model_dump(mode="json"))
            nuevos_agregados += 1

    # 5. Guardamos las novedades en la Base de Datos
    if nuevos_agregados > 0:
        rama.archivos = archivos_actuales_bd
        session.add(rama)
        session.commit()
        session.refresh(rama)

    return {"mensaje": f"Sincronización exitosa. Se agregaron {nuevos_agregados} archivos."}

"""

#COMO SERIA EL ENDOPOINT PARA INICIAR LA SINCRONIZACION
"""
@app.post("/admin/sincronizar-google-drive")
def endpoint_sincronizar(
    nombre_rama: str, 
    folder_id_drive: str, 
    session: Session = Depends(get_session)
):
    # Cargas tus credenciales guardadas de Service Account o OAuth2
    creds = cargar_credenciales_google() 
    
    resultado = sincronizar_archivos_existentes_drive(
        session=session, 
        folder_id_drive=folder_id_drive, 
        nombre_rama_destino=nombre_rama, 
        credentials=creds
    )
    
    return resultado
"""

#--------------------------------------------------------------CLASE PROVEEDOR GOOGLE DRIVE-----------------------------------------------------
"""
# Instalar: pip install google-api-python-client google-auth
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
import io

class GoogleDriveProvider(UnidadProveedora):
    def __init__(self, folder_id: str, credentials):
        self.folder_id = folder_id
        self.origen = "Google"
        # Inicializa el cliente oficial de Google Drive API
        self.service = build('drive', 'v3', credentials=credentials)

    def crear_rama(self, nombre_rama: str) -> str:
        file_metadata = {
            'name': nombre_carpeta,
            'mimeType': 'application/vnd.google-apps.folder' # 👈 Le dice a Google que es una carpeta
        }
        folder = self.service.files().create(body=file_metadata, fields='id').execute()
        return folder.get('id') # Retorna el ID generado por Google Drive

    def eliminar_rama(self, folder_id: Optional[str] = None) -> bool:
        if not folder_id:
            return False
            
        try:
            # Borra la carpeta y todo su contenido en Google Drive
            self.service.files().delete(fileId=folder_id).execute()
            return True
        except Exception as e:
            print(f"Error al eliminar en Google Drive: {e}")
            return False

    def crear_archivo(self, archivo_bytes: bytes, nombre_archivo: str) -> str:
        file_metadata = {
            'name': nombre_archivo,
            'parents': [self.folder_id]
        }
        media = MediaIoBaseUpload(io.BytesIO(archivo_bytes), resumable=True)
        file = self.service.files().create(
            body=file_metadata, media_body=media, fields='id, webViewLink'
        ).execute()

        drive_id = file.get('id')            # 👈 El ID oficial generado por Google
        url_descarga = file.get('webViewLink')
        
        # Devuelve el link público/visualizador de Google Drive
        return url_descarga, self.origen, drive_id

    def eliminar_archivo(self, nombre_archivo: str) -> bool:
        # Busca el ID del archivo por nombre dentro de la carpeta y lo elimina
        query = f"name = '{nombre_archivo}' and '{self.folder_id}' in parents and trashed = false"
        results = self.service.files().list(q=query, fields="files(id)").execute()
        files = results.get('files', [])
        
        for file in files:
            self.service.files().delete(fileId=file['id']).execute()
        return True

    def eliminar_archivo(self, id_archivo: str, nombre_archivo: str):
        # Google Drive ignora el nombre y usa el ID directamente
        self.service.files().delete(fileId=id_archivo).execute()
"""
#--------------------------------------------------------------FIN CLASE PROVEEDOR GOOGLE DRIVE-------------------------------------------------
