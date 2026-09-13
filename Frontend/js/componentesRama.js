import { cargarComponentesPlantillaRama, escribirTextoARama, ocultarArchivos, renderizarArchivo,
        validarElemento, validarObjeto, cargarClonPlantillaPorId} from './utils.js';

import { agregarEventosARama } from './eventos.js';

import {nuevaRama, nuevoArchivo} from './main.js';

/**-------------------------------------------------------------------------------------------------------------------------------------------- */

function cerrarModal() {
    const modal = document.getElementById("modal-archivo");
    if (!modal) return
    modal.classList.add("oculto");
}

function ejecutarCreacionElemento(rama){
    const modal = document.getElementById('modal-boton-crear');
    if (!modal) return Promise.resolve(null);

    modal.classList.remove('oculto');

    // 1. Agregamos "resolve" como parámetro
    return new Promise((resolve) => {
        const botonCancelar = document.getElementById("btn-crear-cancelar");
        const botonCarpeta = document.getElementById("btn-carpeta");
        const botonArchivo = document.getElementById("btn-archivo");

        // Función interna para ocultar y resolver la promesa
        const cerrarYResolver = (tipo) => {
            modal.classList.add('oculto');
            resolve(tipo); // Retorna 'carpeta' o 'archivo'
        };

        // Escuchamos el clic una sola vez
        botonCancelar.addEventListener("click", () => cerrarYResolver('cancelar'), { once: true });
        botonCarpeta.addEventListener("click", () => cerrarYResolver('carpeta'), { once: true });
        botonArchivo.addEventListener("click", () => cerrarYResolver('archivo'), { once: true });
    });
}
function crearBotonCrear(rama){
    const clon = cargarClonPlantillaPorId('plantilla-boton-crear');
    const divBotonCrear = clon.querySelector('.div-boton-crear');

    divBotonCrear.addEventListener('click', async (e) =>{
        //Evita que se cierre la carpeta al hacer clic en el botón
        e.stopPropagation();
        const eleccion = await ejecutarCreacionElemento();

        if (eleccion === 'carpeta') {
            nuevaRama();
        } else if (eleccion === 'archivo') {
            nuevoArchivo();
        }
        else{
            cerrarModal();
        }
    });
    
    return divBotonCrear;
}
export function crearArchivos(contenedorArchivos, rama){

    validarElemento(contenedorArchivos);
    validarObjeto(rama);
    //Limpio el DOM
    contenedorArchivos.replaceChildren();

    //Evita algun error si la lista esta corrupta
    const listaArchivos = Array.isArray(rama.archivos) ? rama.archivos: [];

    const fragmento = document.createDocumentFragment();
    //Por cada vuelta se crea una copia nueva y se agrega a la pantalla.
    listaArchivos.forEach(archivo =>{
        validarObjeto(archivo);
        const carpetaArchivo = renderizarArchivo(archivo);
        fragmento.appendChild(carpetaArchivo);
    });

    //Creamos el boton que esta debajo de todos los archivos "[+]".
    const botonCrear = crearBotonCrear(rama); //Le paso la rama porque cuando se cree un elemento tiene que ser en esa rama
    validarElemento(botonCrear);
    fragmento.appendChild(botonCrear);
    //Inyectamos todo en el DOM de una sola vez
    contenedorArchivos.appendChild(fragmento); 
}

/**-------------------------------------------------------------------------------------------------------------------------------------------- */

function borrarMensajeDeBienvenida(){
    const mensajeHTML = document.querySelector('.mensaje-bienvenida')
    if(mensajeHTML){
        mensajeHTML.remove();
    }
}
export function crearComponentesRama(rama){
    //Borramos el mensaje de bienvenida
    borrarMensajeDeBienvenida();
    
    const { contenedorRamaPadre, contenedorRama, contenedorArchivos } = cargarComponentesPlantillaRama();

    escribirTextoARama(contenedorRama,rama);

    ocultarArchivos(contenedorArchivos);

    //Indicador de si los archivos ya se construyeron
    let archivosCargados = false;
    agregarEventosARama(contenedorRama,contenedorArchivos,rama,archivosCargados);
   
    return contenedorRamaPadre;
}