import { cargarComponentesPlantillaRama, escribirTextoARama, ocultarArchivos, renderizarArchivo,
        validarElemento, validarObjeto, cargarClonPlantillaPorId} from './utils.js';

import { agregarEventosARama } from './eventos.js';

/**-------------------------------------------------------------------------------------------------------------------------------------------- */
function ejecutarCreacionElemento(rama){
    console.log(`Click en el boton crear carpeta/archivo en la carpeta ${rama.nombre}`);
}
function crearBotonCrear(rama){
    const clon = cargarClonPlantillaPorId('plantilla-boton-crear');
    const divBotonCrear = clon.querySelector('.div-boton-crear');

    divBotonCrear.addEventListener('click', (e) =>{
        //Evita que se cierre la carpeta al hacer clic en el botón
        e.stopPropagation();
        //Esta va a ser la funcion que se va a llamar cuando se apriete el boton "[+]".
        ejecutarCreacionElemento(rama);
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