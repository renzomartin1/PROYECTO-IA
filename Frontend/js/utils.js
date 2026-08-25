
import { agregarEventosAArchivo } from './eventos.js';

/**-------------------------------------------------------------------------------------------------------------------------------------------- */
// se usa en: agregarEventosARama, agregarEventosAArchivo
export function quitarEstiloVisualElemento(elemento){
    if (elemento && elemento instanceof HTMLElement) {
        elemento.classList.remove('seleccionado');
    }
}
export function agregarEstiloVisualElemento(elemento){
    if (elemento && elemento instanceof HTMLElement) {
        elemento.classList.add('seleccionado');
    }
}
export function ocultarArchivos(contenedor){
    // Manejo de visibilidad mediante clases CSS 
    contenedor.classList.add('oculto');
}
export function mostrarArchivos(contenedor){
    contenedor.classList.remove('oculto');
}

/**--------------------------------------------------------------------------------------------------------------------------------------------- */
//se usa siempre que se quiera crear un nuevo archivo
export function renderizarArchivo(archivo){

    const carpetaArchivo = cargarComponentesPlantillaArchivo();

    escribirTextoAArchivo(carpetaArchivo,archivo);

    agregarEventosAArchivo(carpetaArchivo,archivo);

    return carpetaArchivo;
}
/**-------------------------------------------------------------------------------------------------------------------------------------------- */

/**--------------------------------------------------------------------------------------------------------------------------------------------- */
export function escribirTextoARama(contenedor,rama){
    //Si rama.archivos es null, listaArchivos pasa a ser []
    const listaArchivos = Array.isArray(rama.archivos) ? rama.archivos : [];
    //Sanitización y Renderizado Seguro (evita inyección HTML XSS)
    const nombreSeguro = rama.nombre ? String(rama.nombre) : 'Carpeta sin nombre';
    contenedor.textContent = `📁 ${nombreSeguro} (${listaArchivos.length} archivos)`;
}
export function escribirTextoAArchivo(contenedor,archivo){
    const nombreSeguro = archivo.nombre? String(archivo.nombre): 'Archivo sin nombre';
    contenedor.textContent = nombreSeguro;
}
/**--------------------------------------------------------------------------------------------------------------------------------------------- */


/**--------------------------------------------------------------------------------------------------------------------------------------------- */
export function cargarElementoPorID(idElemento){
    const elemento = document.getElementById(idElemento);
    if(!elemento){
        throw new Error(`No existe el elemento ${idElemento} en el DOM.`);
    }
    return elemento;
}
//----------------------------------------------------------------------------------------------------------------------------------------------
export function cargarContenedorPrincipal(){
    return cargarElementoPorID('contenedor-principal');
}
export function cargarClonPlantillaPorId(idPlantilla){
    const plantilla = document.getElementById(idPlantilla);
    if (!plantilla) {
        throw new Error(`No se encontró la plantilla '${idPlantilla}' en el DOM.`);
    }
    return plantilla.content.cloneNode(true);
}
export function cargarComponentesPlantillaRama() {
    // Usamos la función que clona directamente (si falla, lanza un throw)
    const clonPlantilla = cargarClonPlantillaPorId('plantilla-carpeta');

    const contenedorRamaPadre = clonPlantilla.querySelector('.contenedor-carpeta');
    const contenedorRama = clonPlantilla.querySelector('.carpeta');
    const contenedorArchivos = clonPlantilla.querySelector('.carpetas-archivos');

    // Validación de seguridad estructural
    if (!contenedorRamaPadre || !contenedorRama || !contenedorArchivos) {
        throw new Error("La plantilla 'plantilla-carpeta' no tiene la estructura HTML esperada.");
    }

    // Retornamos un objeto con propiedades con nombre
    return {
        contenedorRamaPadre,
        contenedorRama,
        contenedorArchivos
    };
}
export function cargarComponentesPlantillaArchivo(){
    const clon = cargarClonPlantillaPorId('plantilla-archivo');
    const carpetaArchivo = clon.querySelector('.carpeta-archivo');
    if(!carpetaArchivo){
        throw new Error("La plantilla 'plantilla-archivo' no tiene la estructura HTML esperada.");
    }
    return carpetaArchivo;
}
/**-------------------------------------------------------------------------------------------------------------------------------------------- */


export function validarElemento(elemento){
    if (!elemento || !(elemento instanceof HTMLElement)) {
        throw Error(`No existe el elemento ${elemento} en el DOM`);
    }
}
export function validarObjeto(objeto){
    if (!objeto || typeof objeto !== 'object') {
       throw Error(`Se esperaba un objeto. Se obtuvo ${objeto}`);
    }
}