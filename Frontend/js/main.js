import { crearComponentesRama } from './componentesRama.js';
import { renderizarArchivo, cargarContenedorPrincipal, cargarElementoPorID, escribirTextoARama, validarObjeto } from './utils.js';
import { estado, desseleccionarArchivo, desseleccionarRama , actualizarBarraInfo } from './estado.js';

const API_BASE_URL = 'http://127.0.0.1:8000';


/**---------------------------------------------------------------ACTUALIZAR-------------------------------------------------------------------- */
function crearRamas(fragmento,ramas){
    //Por cada carpeta creo un contenedor para esa carpeta
    ramas.forEach(rama =>{
        validarObjeto(rama); // Blindaje contra elementos nulos
        const contenedorCarpetaPadre = crearComponentesRama(rama);
        if(contenedorCarpetaPadre){
            fragmento.appendChild(contenedorCarpetaPadre);
        }
    });
}
function mensajeComercialDeInicio(contenedor,ramas){
    if (ramas.length === 0) {
         contenedor.innerHTML = `
            <div class="mensaje-bienvenida">
                <p>No hay carpetas creadas aún. Hacé clic en "Nueva Carpeta" para comenzar.</p>
            </div>
        `;
        return true;
    }
    return false;
}
function verificarQueRamasSeaArray(ramas){
     if (!Array.isArray(ramas)) {
        const error = new TypeError("La respuesta del servidor no tiene un formato válido (se esperaba un Array).");
        error.esErrorDeNegocio = true; 
        throw error;       
    }
}
//-----------------------------------------------------------------------------------------------------------------------------------------------
async function actualizar(){
    const contenedorPrincipal = cargarContenedorPrincipal();
    desseleccionarArchivo();
    desseleccionarRama();
    limpiarBuscador();
    contenedorPrincipal.replaceChildren();
    actualizarBarraInfo();
    try{
        const ramas = await apiObtenerTodasLasRamas();

        verificarQueRamasSeaArray(ramas);

        if(mensajeComercialDeInicio(contenedorPrincipal,ramas)){
            return;
        }
        // Usamos DocumentFragment para insertar todas las ramas de un solo golpe 
        const fragmento = document.createDocumentFragment();

        crearRamas(fragmento,ramas);
    
        //Una sola actualización del DOM
        contenedorPrincipal.appendChild(fragmento);

    }catch(error){
       manejarError(error, "Actualizar");
    }
}
/**----------------------------------------------------------------FIN ACTUALIZAR--------------------------------------------------------------- */


/**------------------------------------------------------------NUEVA CARPETA, NUEVO ARCHIVO, ELIMINAR------------------------------------------- */
async function nuevaRama(){
    const nombre = prompt("Introduce el nombre de la nueva carpeta:");
   
    const nombreLimpio = nombre?.trim();
    if (!nombreLimpio) return;

    //Construyo el Objeto 
    const payload = {
        nombre: nombre.trim(),
        archivos: []
    };

    try{
        const nuevaRama = await apiCrearNuevaRama(payload);
        validarObjeto(nuevaRama);
        //Buscamos el contenedor principal donde viven todas las carpetas
        const contenedorPrincipal = cargarContenedorPrincipal();
        const nuevoContenedorRamaPadre = crearComponentesRama(nuevaRama);
        //Lo agregamos directamente al final sin tocar lo que ya está en pantalla
        contenedorPrincipal.appendChild(nuevoContenedorRamaPadre);
      
    }catch (error) {
        manejarError(error, "nuevaRama");
    }
}
//-----------------------------------------------------------------------------------------------------------------------------------------------
function verificarQueArchivosSeaArray(archivos){
    return Boolean(Array.isArray(archivos));
}
function verificaSiHayRamaSeleccionada(){
    if(!estado.ramaSeleccionada){
        alert("Por favor, seleccioná una carpeta para agregar el archivo.");
    }
    return Boolean(estado.ramaSeleccionada);
}
function verificarSiHayArchivoFisico(archivoFisico){
    // Si el usuario abrió el explorador pero tocó "Cancelar", no hacemos nada
    if (!archivoFisico) {
        alert("Por favor, elegí un archivo de tu computadora.");
    }
    return Boolean(archivoFisico);
}
function limpiarInput(input){
    //Limpiamos la selección previa para detectar siempre el evento 'change'
    input.value = '';
}
function actualizarVistaDeRamaSeleccionada(){
    const contenedorRamaActual = estado.elementoRamaSeleccionada || document.querySelector('.carpeta.seleccionado');
    if (!contenedorRamaActual) {
        throw Error("No se pudo actualizar la vista de la carpeta");
    }
    escribirTextoARama(contenedorRamaActual,estado.ramaSeleccionada);
    return contenedorRamaActual;
}
async function nuevoArchivo(){ 
    if(!verificaSiHayRamaSeleccionada()) return;
    //Obtenemos el input oculto del DOM
    const inputArchivo = cargarElementoPorID('input-archivo');
    limpiarInput(inputArchivo);
   
    inputArchivo.addEventListener('change', async () => {
        // Capturamos el archivo binario seleccionado
        const archivoFisico = inputArchivo.files[0];
        if(!verificarSiHayArchivoFisico(archivoFisico)) return;

        try{
            //Preparamos el FormData 
            const formData = new FormData();
            formData.append('archivo', archivoFisico); // El nombre 'archivo' coincide con archivo: UploadFile en FastAPI

            const nuevoArchivo = await apiCrearNuevoArchivo(formData);
        
            const nuevoArchivoObjeto = {
                nombre: archivoFisico.filename || archivoFisico.name,
                url_descarga: nuevoArchivo.url
            };
            
            estado.ramaSeleccionada.archivos = Array.isArray(estado.ramaSeleccionada.archivos) ? estado.ramaSeleccionada.archivos : [];
            estado.ramaSeleccionada.archivos.push(nuevoArchivoObjeto);
            // Actualizamos la vista LOCALMENTE sin llamar al backend de nuevo
            const contenedorRamaActual = actualizarVistaDeRamaSeleccionada();
            //Si estoy en la cafrpeta actual, entonces carpetas-archivos ya no esta oculto
            const contenedorArchivos = contenedorRamaActual.parentElement.querySelector('.carpetas-archivos'); 
              
            const elementoArchivo = renderizarArchivo(nuevoArchivoObjeto);
            //  Insertamos el nuevo nodo antes del botón [+] si existe, o al final
            const contenedorBoton = contenedorArchivos.querySelector('.div-boton-crear');
            contenedorBoton.before(elementoArchivo);
                            
        }catch (error){
           manejarError(error,"nuevoArchivo");
        }

    }, {once:true});
    
    inputArchivo.click();
}
//-----------------------------------------------------------------------------------------------------------------------------------------------
function verificarSiHayRamaOArchivoSeleccionado(){
    if (!estado.ramaSeleccionada && !estado.archivoSeleccionado) {
        alert("Por favor, seleccioná una carpeta o un archivo para eliminar.");
    } 
    return Boolean(estado.ramaSeleccionada || estado.archivoSeleccionado);
}

async function eliminar(){
    if(!verificarSiHayRamaOArchivoSeleccionado()) return;
    
    try{    
        //Eliminar archivo
        if(estado.archivoSeleccionado){
            // Confirmación de seguridad previa
            const confirmar = confirm(`¿Estás seguro de que querés eliminar el archivo "${estado.archivoSeleccionado.nombre}"?`);
            if (!confirmar) return;
      
            const nombreRama = encodeURIComponent(estado.ramaSeleccionada.nombre);
            const nombreArchivo = encodeURIComponent(estado.archivoSeleccionado.nombre);
            await apiEliminarArchivo(nombreRama,nombreArchivo);
            
            estado.ramaSeleccionada.archivos = removerArchivoDeArray(estado.ramaSeleccionada.archivos, estado.archivoSeleccionado.nombre);
            
            removerElementoDelDOM(estado.elementoArchivoSeleccionado);
            escribirTextoARama(estado.elementoRamaSeleccionada,estado.ramaSeleccionada);
            desseleccionarArchivo();
          
        //Eliminar carpeta / rama completa
        }else if(estado.ramaSeleccionada){
            const nombreRama = encodeURIComponent(estado.ramaSeleccionada.nombre);
            await apiEliminarRama(nombreRama);
            removerRamaSeleccionadaDelDOM(estado.elementoRamaSeleccionada);
            desseleccionarArchivo();
            desseleccionarRama();
        }
        actualizarBarraInfo();
        
    }catch(error){
        manejarError(error, "Eliminar");
    }
}
/**-------------------------------------------------------------FIN CARPETA,NUEVO ARCHIVO,ELIMINAR---------------------------------------------- */


/**--------------------------------------------------------------PEGAN A LA API----------------------------------------------------------------- */

async function apiObtenerTodasLasRamas(){
    const respuesta = await fetch(`${API_BASE_URL}/ramas`);

    //verificarRespuestaOk(respuesta);
    if(!respuesta.ok){
        const errorData = await respuesta.json().catch(() => ({detail : "No se pudo obtener las ramas del servidor"}));
        const error = new Error(errorData.detail);
        error.esErrorDeNegocio = true;
        throw error;
    }
    
    return await respuesta.json();
}

async function apiObtenerRamaPorNombre(nombreRama){
    const respuesta = await fetch(`${API_BASE_URL}/ramas/por/nombre/${nombreRama}`);
   
    if (respuesta.status === 404) {
        return null;
    }

    if(!respuesta.ok){
        const errorData = await respuesta.json().catch(() => ({ detail: "Error interno del servidor" }));
        const err = new Error(errorData.detail || "No se pudo realizar la búsqueda");
        err.causaBackend = true;
        throw err;
    }

    try{
        return await respuesta.json()
    }
    catch{
        throw new Error("El servidor no devolvio una respuesta valida (JSON corrupto)");
    }
}

async function apiCrearNuevaRama(payload){
    const respuesta = await fetch(`${API_BASE_URL}/ramas`, {
        method: 'POST',
        headers: {
            'Content-Type':'application/json',
            'Accept': 'application/json'
        },
        body: JSON.stringify(payload)
    });
    // Manejo defensivo de errores HTTP
    if (!respuesta.ok) {
        const errorData = await respuesta.json().catch(() => ({ detail: "Error interno del servidor" }));
        throw new Error(errorData.detail || "No se pudo crear la carpeta");
    }
    return await respuesta.json().catch(()=> ({ok:true}));

}

async function  apiCrearNuevoArchivo(formData) {
    const respuesta = await fetch(`${API_BASE_URL}/ramas/crear/archivo/${encodeURIComponent(estado.ramaSeleccionada.nombre)}`, {
        method: 'POST',
        body: formData
    });
    if (!respuesta.ok) {
        const errorData = await respuesta.json().catch(() => ({ detail: "Error interno del servidor" }));;
        throw new Error(errorData.detail || "No se pudo crear el archivo");
    }
    // ⚠️ Si el server responde 200/201 pero sin un JSON válido, lanzamos un error explícito
    try {
        return await respuesta.json();
    } catch {
        throw new Error("El servidor no devolvió una respuesta válida (JSON corrupto).");
    }
}

async function apiEliminarArchivo(nombreRama,nombreArchivo){
    const respuesta = await fetch(`${API_BASE_URL}/ramas/eliminar/archivo/por/nombre/${nombreRama}/${nombreArchivo}`, {
        method: 'DELETE'
    });

    // Si la respuesta no fue exitosa (status 400, 404, 500, etc.)
    if (!respuesta.ok) {
    // Intentamos leer el JSON de error de FastAPI. Si falla (ej: error 500 html), usamos un texto por defecto.
        const errorData = await respuesta.json().catch(() => ({ detail: "Error interno del servidor" }));
        const error = new Error(errorData.detail || "No se pudo eliminar el archivo en el servidor");
        error.esErrorDeNegocio = true;
        throw error;
    }

    // Si la respuesta fue exitosa (status 200/204)
    return await respuesta.json().catch(() => ({ ok: true }));
}

async function apiEliminarRama(nombreRama){
    const respuesta = await fetch(`${API_BASE_URL}/ramas/eliminar/rama/por/nombre/${nombreRama}`,{
        method: 'DELETE'
    });

    // Si la respuesta no fue exitosa (status 400, 404, 500, etc.)
    if (!respuesta.ok) {
        // Intentamos leer el JSON de error de FastAPI. Si falla (ej: error 500 html), usamos un texto por defecto.
        const errorData = await respuesta.json().catch(() => ({ detail: "No se pudo eliminar la rama del servidor" }));
        const error = new Error(errorData.detail);
        error.esErrorDeNegocio = true;
        throw error;
    }

    // Si la respuesta fue exitosa (status 200/204)
    return respuesta.json().catch(() => ({ ok: true }));
}

/**---------------------------------------------------------------FIN PEGAN A LA API----------------------------------------------------------- */


/**-------------------------------------------------------------------DETERMINISTAS------------------------------------------------------------ */
function removerArchivoDeArray(archivos,nombreArchivoAEliminar){
    if(!Array.isArray(archivos)) return [];
    return archivos.filter(a => a.nombre !== nombreArchivoAEliminar);
}
//----------------------------------------------------------------------------------------------------------------------------------------------
function removerElementoDelDOM(elemento){
    //Eliminamos SOLO el nodo del archivo del DOM (Súper eficiente, sin reflow de la lista)
    if (elemento && elemento instanceof HTMLElement) {
        elemento.remove();
    }
}
//----------------------------------------------------------------------------------------------------------------------------------------------
function removerRamaSeleccionadaDelDOM(elementoRama){
    // Buscamos el nodo contenedor completo de la carpeta actual en el DOM
        const ramaActual = elementoRama ||  document.querySelector('.carpeta.seleccionado');
        if (ramaActual) {
            // El contenedor principal incluye la carpeta y sus archivos
            const contenedorRama = ramaActual.closest('.contenedor-carpeta');
            if (contenedorRama) {
                contenedorRama.remove(); // Desaparece del DOM suavemente
            }
        }
}
/**--------------------------------------------------------------FIN DEETERMINISTAS------------------------------------------------------------- */


/**----------------------------------------------------------------------GLOBALES--------------------------------------------------------------- */
function limpiarBuscador(){
    const buscador = cargarElementoPorID('input-buscador');
    if(buscador) buscador.value = "";
}
/**-----------------------------------------------------------------FUNCIONES GLOBALES---------------------------------------------------------- */


/**--------------------------------------------------------------INICIO MANEJADOR DE ERRORES---------------------------------------------------- */
function manejarError(error, contexto = "Operacion de API"){

    // -------------------------------------------------------------
    // REPORTE PARA EL PROGRAMADOR (Consola agrupada)
    // -------------------------------------------------------------
    // Usamos groupCollapsed para que la consola quede limpia por defecto
    console.groupCollapsed(`❌ [Error en ${contexto}]: ${error.message || 'Error Desconocido'}`);
    
    console.error("Objeto Error completo (StackTrace):", error);
    
    if (error.esErrorDeNegocio) {
        console.info("ℹ️ Tipo: Validación enviada por el Backend (FastAPI).");
    } else if (!navigator.onLine) {
        console.warn("⚠️ Tipo: Dispositivo sin conexión a Internet.");
    } else {
        console.warn("⚠️ Tipo: Error técnico / JS / Red inesperado.");
    }

    console.groupEnd(); // Cierra el grupo visual en la consola


    //ALERTS para el usuario

    //Sin conexión a Internet local
    if (!navigator.onLine) {
        alert("Parece que te quedaste sin conexión a Internet.");
        return;
    }
   
    //Fallo de red / Servidor backend no responde (fetch falla)
    const esErrorRed = error.name === "TypeError" && (
    error.message.toLowerCase().includes("fetch") || 
    error.message.toLowerCase().includes("failed") ||
    error.message.toLowerCase().includes("network")
    );
    if (esErrorRed) {
        alert("No se pudo conectar con el servidor. Por favor, verificá tu conexión.");
        return;
    }

    //Error descriptivo de FASTapi
    if (error.esErrorDeNegocio) {
        alert(error.message);
        return;
    }

    //Errores HTTP controlados (404, 500, etc.) o errores genéricos
    alert("Ocurrió un error inesperado, por favor intentelo mas tarde.");
}
/**---------------------------------------------------------------FIN MANEJADOR DE ERRORES-------------------------------------------------------*/


/**---------------------------------------------------------BARRA BUSQUEDA---------------------------------------------------------------------- */
function inicializarBuscador(){
    //const inputBuscador = document.getElementById('input-buscador');
    const inputBuscador = cargarElementoPorID('input-buscador');
  
    inputBuscador.addEventListener('keydown',function(event){
        if(event.key === 'Enter'){
            const textoBusqueda = inputBuscador.value.trim();
            ejecutarBusqueda(textoBusqueda);
        }
    });
    // Opcional: Si el usuario limpia el campo completamente, restaurar la vista original
    inputBuscador.addEventListener('input', function () {
        if (inputBuscador.value.trim() === '') {
            actualizar();
        }
    });
}
//----------------------------------------------------------------------------------------------------------------------------------------------
function crearMensajeVacio(texto){
    const mensajeVacio = document.createElement('p');
    mensajeVacio.className = 'mensaje-busqueda-vacia';
    mensajeVacio.textContent = `No se encontraron resultados para "${texto}"`;
    return mensajeVacio;
}

async function ejecutarBusqueda(textoBusqueda){
    const contenedorPrincipal = cargarContenedorPrincipal();

    try{
        const nombreRama = encodeURIComponent(textoBusqueda);
        const rama = await apiObtenerRamaPorNombre(nombreRama); 
        //Si la carpeta no se encuentra (HTTP 404)
        if (!rama) {
            contenedorPrincipal.replaceChildren(); // Limpiamos la pantalla
            const elementoMensajeVacio = crearMensajeVacio(textoBusqueda);
            contenedorPrincipal.appendChild(elementoMensajeVacio);
            return;
        }
        validarObjeto(rama);
        const contenedorCarpeta = crearComponentesRama(rama);
        contenedorPrincipal.replaceChildren(contenedorCarpeta);
      
    }catch(error){
        manejarError(error,"Ejecutar Busqueda");
    }
}
/** --------------------------------------------------------------FIN BARRA BUSQUEDA-------------------------------------------------------------*/


/**--------------------------------------------------------INIT--------------------------------------------------------------------------------- */
document.addEventListener("DOMContentLoaded", () =>{
    console.log("La pagina cargo por completo, llamando al backend ...");
    //Cargar datos iniciales e iniciar componentes
    actualizar();
    inicializarBuscador();

    //Vincular eventos a los botones de la interfaz
    document.getElementById('btn-actualizar')?.addEventListener('click', actualizar);
    document.getElementById('btn-nueva-carpeta')?.addEventListener('click', nuevaRama);
    document.getElementById('btn-nuevo-archivo')?.addEventListener('click', nuevoArchivo);
    //document.getElementById('btn-abrir')?.addEventListener('click', abrir);
    document.getElementById('btn-eliminar')?.addEventListener('click', eliminar);
});

