/**Esta es la funcion principal, le pega al backend (GET) para traer todas las carpetas guardadas en la base de datos */
async function actualizar(){
    try{
        const respuesta = await fetch('http://127.0.0.1:8000/ramas');
        if(!respuesta.ok){
            const errorData = await respuesta.json().catch(() => ({ detail: `Error HTTP ${respuesta.status}` }));
            throw new Error(errorData.detail);
        }
    
        const ramas = await respuesta.json();
        //Cargo el contenedor principal.
        //EL contenedor principal es el mas externo de todos, es el "body" de mis sistemas de archivos
        const contenedorPrincipal = document.getElementById('contenedor-principal');
        contenedorPrincipal.innerHTML = ``;
        const buscador = document.getElementById('input-buscador');
        buscador.value = "";
        //Recorremos todas las carpetas.
        //Por cada carpeta creo un contenedor para esa carpeta
        ramas.forEach(rama =>{
            const contenedorCarpeta = crearComponentesCarpeta(rama);
            contenedorPrincipal.appendChild(contenedorCarpeta);
        });
    }catch(error){
        if (error instanceof TypeError && error.message.includes('fetch')) {
            alert("No se pudo conectar con el servidor. ¿Está encendido en WSL?");
        } else {
            alert(`Error del servidor: ${error.message}`);
        }
        console.error("Detalle:", error);
    }
}

/**-------------------------------------------------------------------------------------------------------------------------------------------- */
function inicializarBuscador(){
    const inputBuscador = document.getElementById('input-buscador');
    inputBuscador.addEventListener('keydown',function(event){
        if(event.key === 'Enter'){
            const textoBusqueda = inputBuscador.value.trim();
            ejecutarBusqueda(textoBusqueda);
        }
    });
}
/**------------------------------------------------------------------------------------------------------------------------------------------- */
async function ejecutarBusqueda(textoBusqueda){
    if(textoBusqueda === ""){
        actualizar();
        return;
    }
    try{
        const respuesta = await fetch(`http://127.0.0.1:8000/ramas/por/nombre/${textoBusqueda}`);
        // 404, 400
        if(!respuesta.ok){
            const errorData = await respuesta.json();
            throw new Error(errorData.detail);
        }

        const rama = await respuesta.json();
        const contenedorPrincipal = document.getElementById('contenedor-principal');
        contenedorPrincipal.innerHTML = ``;
        const contenedorCarpeta = crearComponentesCarpeta(rama);
        contenedorPrincipal.appendChild(contenedorCarpeta);
    
    }catch(error){
        alert("Hubo un error al ejecutar el buscador: " + error.message );
        console.error("Mensaje del servidor: " + error.message);
    }
}

/** --------------------------------------------------------------------------------------------------------------------------------------------*/
//Le pasamos una carpeta de la lista de diccionarios
function crearComponentesCarpeta(rama){
    const plantilla = document.getElementById('plantilla-carpeta');
    //Clonamos la estructura completa del html. Si no clonaria la estructura estaria pisando lo de las carpetas anteriores, 
    //solo veria la última.
    const clon = plantilla.content.cloneNode(true);
    const contenedorCarpeta = clon.querySelector('.contenedor-carpeta'); // contenedor-carpeta[ carpeta["nombre"]  carpetas-archivos["archivos"] ]
    const carpeta = clon.querySelector('.carpeta');
    const carpetasYArchivos = clon.querySelector('.carpetas-archivos');
    carpetasYArchivos.style.display = 'none'; //Los archivos empiezan ocultos, solo se muestra el nombre de la carpeta, hasta que se hace click.

    carpeta.textContent = `📁 ${rama.nombre} (${rama.archivos.length} archivos)`;
    carpeta.addEventListener('click', ()=>{
        if(carpetasYArchivos.style.display !== 'block'){
            //LLamamos a la funcion que recorre todos archivos y les crea su contenedor individual.
            //Le pasamos el contenedor que va a tener todos los archivos (los div´s individuales)
            crearCarpetasYArchivos(carpetasYArchivos, rama)
            carpetasYArchivos.style.display = 'block';
            
        }else{
            carpetasYArchivos.style.display = 'none';
        }
    });

    return contenedorCarpeta;
}
/**--------------------------------------------------------------------------------------------------------------------------------------------- */
function crearCarpetasYArchivos(carpetasYArchivos, rama){
    carpetasYArchivos.innerHTML = ``;
    const plantillaArchivo = document.getElementById('plantilla-archivo');
    //Por cada vuelta se crea una copia nueva y se agrega a la pantalla.
    rama.archivos.forEach(archivo =>{
        const clon = plantillaArchivo.content.cloneNode(true);
        const carpetaArchivo = clon.querySelector('.carpeta-archivo');
        carpetaArchivo.textContent = archivo;
        carpetasYArchivos.appendChild(carpetaArchivo);
    });
    //Creamos el boton que esta debajod e todos los archivos "[+]".
    const botonCrear = crearBotonCrear(rama);
    carpetasYArchivos.appendChild(botonCrear);
    //Desplegamos la lista de archivos (esta funcion se llamaba cuando haciamos click en la carpeta que queriamos desplegar).
    carpetasYArchivos.style.display = 'block';
}
/**--------------------------------------------------------------------------------------------------------------------------------------------- */

/** Es el boton debajo de todos los archivos "[+]" */
function crearBotonCrear(rama){
    const plantillaBoton = document.getElementById('plantilla-boton-crear');
    const clon = plantillaBoton.content.cloneNode(true);
    const divBotonCrear = clon.querySelector('.div-boton-crear');
    
    divBotonCrear.addEventListener('click', (e) =>{
        e.stopPropagation(); // Evita que se cierre la carpeta al hacer clic en el botón
        //Esta va a ser la funcion que se va a llamar cuando se apriete el boton "[+]".
        //Es para crear un nuevo archivo.
        ejecutarCreacionElemento(rama);
    });

    return divBotonCrear;
}
/**--------------------------------------------------------------------------------------------------------------------------------------------- */
/** Funcion crear un nuevo archivo */
function ejecutarCreacionElemento(rama){
    console.log(`Click en el boton crear carpeta/archivo en la carpeta ${rama.nombre}`);
}
/*---------------------------------------------------------------------------------------------------------------------------------------------* */


/** Esta funcion se va a ejecutar cuando se apriete el boton "Nueva carpeta" (el boton de la barra de navegacion horizontal)*/
async function nuevaCarpeta(){

    const nombre = prompt("Introduce el nombre de la nueva carpeta:");
    //Primero verifico que el nombre no sea "", null o undefined. 
    //trim() borra espacios, detecta "  ", lo convierte en "" y dispara el return.
    if(!nombre || !nombre.trim()) return;
    const entrada = prompt("Introduce el nombre de los archivos separados por coma: ej archivo1.pdf, archivo2.pdf");
    if(!entrada || !entrada.trim()) return;
    //Convertimos la cadena en un Array limpiando espacios (trim()).
    //filter(Boolean) elimina elementos vacíos si el usuario puso comas de más (ej: "a.pdf, , b.pdf")
    const archivos = entrada.split(",").map(item => item.trim()).filter(Boolean); //El split los convierte en una lista de strings
  

    //Construyo el Objeto 
    const payload = {
    nombre: nombre.trim(),
    archivos: archivos
    };

    try{
        const respuesta = await fetch('http://127.0.0.1:8000/ramas', {
        method: 'POST',
        headers: {'Content-type':'application/json'},
        body: JSON.stringify(payload)
    });
    if (respuesta.ok){
        actualizar();
    }
    else{
        alert("No se pudo crear la carpeta en el servidor");
    }
    }catch(error){
    console.log("Error al crear carpeta:", error)
    }

}
/**--------------------------------------------------------------------------------------------------------------------------------------------- */

/**Esta funcion se ejecuta cuando se carga el HTML, es decir, se abre la pagina en el navegador y 
en ese instante se ejecuta la funcion para asi llamar a la funcion principal 'actualizar()'*/
document.addEventListener("DOMContentLoaded", () =>{
    console.log("La pagina cargo por completo, llamando al backend ...");
    actualizar();
    inicializarBuscador();
});

