"""
#CUANDO EL ADMIN ENTRA DESED LA WEB

@app.get("/archivos/privados")
def obtener_archivos_privados(
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual) # Valida Token / Login
):
    # Verificación de seguridad de rol
    if usuario.rol != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado")
        
    # La BD filtra antes de responder
    return session.exec(
        select(Archivo).where(Archivo.origen == "local")
    ).all()
"""

"""
#CUANDO EL JEFE ENTRA POR WSP

@app.get("/bot/archivos/todos")
def obtener_todos_los_archivos(
    api_key_bot: str = Header(...), # Valida que la llamada venga de tu Bot
    session: Session = Depends(get_session)
):
    # Devuelve toda la BD sin filtros (Locales + Google Drive)
    return session.exec(select(Archivo)).all()

"""

"""
#CUANDO UN USUARIO COMUN O EMPLEADO ENTRA POR WSP

@app.get("/archivos/publicos")
def obtener_archivos_publicos(session: Session = Depends(get_session)):
    # La BD filtra estrictamente lo proveniente de Google Drive
    return session.exec(
        select(Archivo).where(Archivo.origen == "google_drive")
    ).all()
"""