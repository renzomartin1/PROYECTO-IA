import {estado, desseleccionarArchivo, desseleccionarRama, seleccionarRama, seleccionarArchivo,actualizarBarraInfo } from './estado.js';
import { quitarEstiloVisualElemento, agregarEstiloVisualElemento, ocultarArchivos, mostrarArchivos } from './utils.js';
//import { renderizarArchivo, validarElemento, validarObjeto, cargarClonPlantillaPorId } from './utils.js';
import {crearArchivos} from './componentesRama.js';

export function agregarEventosAArchivo(carpetaArchivo,archivo){
    carpetaArchivo.addEventListener('dblclick', (e) => {
        e.stopPropagation();
        if (archivo.url_descarga) {
            window.open(archivo.url_descarga, '_blank', 'noopener,noreferrer');
        }
    });

    carpetaArchivo.addEventListener('click', (e) => {
        e.stopPropagation();
        const yaEstabaSeleccionado = (estado.archivoSeleccionado === archivo);
        quitarEstiloVisualElemento(estado.elementoArchivoSeleccionado);
        desseleccionarArchivo();
      
        if (!yaEstabaSeleccionado) {
            agregarEstiloVisualElemento(carpetaArchivo);
            seleccionarArchivo(archivo,carpetaArchivo);
        } 
        actualizarBarraInfo();
    });

}
/**--------------------------------------------------------------------------------------------------------------------------------------------- */
function hayRamaPreviaSeleccionadaDistintaARamaActual(contenedorRama){
    return Boolean(estado.elementoRamaSeleccionada && estado.elementoRamaSeleccionada !== contenedorRama);
}
export function agregarEventosARama(contenedorRama,contenedorArchivos,rama,archivosCargados){

    contenedorRama.addEventListener('click', ()=>{
        //Limpiamos cualquier selección de archivo previa
        quitarEstiloVisualElemento(estado.elementoArchivoSeleccionado);
        desseleccionarArchivo();
        
        // Deseleccionar carpeta previa
        if (hayRamaPreviaSeleccionadaDistintaARamaActual(contenedorRama)) {
            // Cierre seguro navegando desde el elemento seleccionado activo
            const contenedorArchivosPrevio = estado.elementoRamaSeleccionada.closest('.contenedor-carpeta')?.querySelector('.carpetas-archivos');
            quitarEstiloVisualElemento(estado.elementoRamaSeleccionada);
            ocultarArchivos(contenedorArchivosPrevio);
            desseleccionarRama();
        }
        // Lógica del interruptor (toggle)
         // SI YA ESTABA SELECCIONADA: La desponemos de azul y borramos la variable
        if (estado.ramaSeleccionada === rama) {
            quitarEstiloVisualElemento(contenedorRama);
            ocultarArchivos(contenedorArchivos);
            desseleccionarRama();
         
        } else {
            // SI NO ESTABA SELECCIONADA: La pintamos de azul y guardamos sus datos
            agregarEstiloVisualElemento(contenedorRama);
            seleccionarRama(rama,contenedorRama);
            // LA CLAVE COMERCIAL (Lazy Rendering / Carga Perezosa):
            // Solo creamos los nodos HTML de los archivos la PRIMERA VEZ que se abre la carpeta.
            if (!archivosCargados) {
                crearArchivos(contenedorArchivos, rama);
                archivosCargados = true;
            } 
            mostrarArchivos(contenedorArchivos);
        }
        actualizarBarraInfo()
    });
}
/**--------------------------------------------------------------------------------------------------------------------------------------------- */