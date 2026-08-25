export const estado = {
    ramaSeleccionada: null,
    archivoSeleccionado: null,
    elementoArchivoSeleccionado: null,
    elementoRamaSeleccionada: null
};

export function desseleccionarArchivo() {

    estado.archivoSeleccionado = null;
    estado.elementoArchivoSeleccionado = null;
}

export function desseleccionarRama(){

    estado.ramaSeleccionada = null;
    estado.elementoRamaSeleccionada = null;
 
}

export function seleccionarArchivo(archivo,carpetaArchivo){
    estado.archivoSeleccionado = archivo;
    estado.elementoArchivoSeleccionado = carpetaArchivo;
}

export function seleccionarRama(rama,carpeta){
    estado.ramaSeleccionada = rama;
    estado.elementoRamaSeleccionada = carpeta;
}

export function actualizarBarraInfo() {
    const barra = document.getElementById('barra-info');
    if(!barra) return;

    if (estado.archivoSeleccionado && estado.ramaSeleccionada) {
        barra.textContent = `Seleccionado: ${estado.ramaSeleccionada.nombre}/${estado.archivoSeleccionado.nombre}`;
    } else if (estado.ramaSeleccionada) {
        barra.textContent = `Seleccionado: ${estado.ramaSeleccionada.nombre}`;
    } else {
        barra.textContent = "Ningún elemento seleccionado";
    } 
}
