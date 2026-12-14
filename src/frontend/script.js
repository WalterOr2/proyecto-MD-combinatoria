// Interfaz web. Aquí NO hay fórmulas del modelo: todos los cálculos los hace
// el backend (src/nucleo.py). Esta página solo envía parámetros, recibe JSON
// y lo presenta (formato de números, barras de texto, tablas y gráficas).

// Clases predefinidas (solo para dibujar el formulario; el backend valida).
const CLASES = [
    { nombre: "minusculas", etiqueta: "a–z", texto: "minúsculas", cantidad: 26 },
    { nombre: "mayusculas", etiqueta: "A–Z", texto: "mayúsculas", cantidad: 26 },
    { nombre: "digitos", etiqueta: "0–9", texto: "dígitos", cantidad: 10 },
    { nombre: "simbolos", etiqueta: "!\"#$%", texto: "símbolos", cantidad: 32 },
];

// Nombres legibles (con tildes) de los identificadores internos.
const NOMBRES_CLASES = {
    minusculas: "minúsculas",
    mayusculas: "mayúsculas",
    digitos: "dígitos",
    simbolos: "símbolos",
};

// Perfiles de atacante. Los valores de r se piden a /api/perfiles.
const PERFILES = [
    { valor: "offline_rapido", texto: "offline-rápido" },
    { valor: "cluster", texto: "clúster" },
    { valor: "offline_lento", texto: "offline-lento" },
    { valor: "online_limitado", texto: "en-línea" },
];
let velocidadesPerfil = {};

// Filas de clases personalizadas (C1, C2, C3, C4).
const FILAS_PERSONALIZADAS = 4;

// Umbrales de la clasificación educativa (solo para dibujar la escala).
const MARCAS_ENTROPIA = [0, 40, 60, 80, 100, 128];
const ANCHO_BARRA = 32;

const ESPACIO_FINO = " ";

let ultimoEscenarioCalculado = null;
let temporizadorEnVivo = null;
let referenciasTiempo = [];
let historialDisponible = false;


// ---------------------------------------------------------------------------
// Utilidades del DOM
// ---------------------------------------------------------------------------

function elemento(id) {
    return document.getElementById(id);
}

function crear(etiqueta, clase, texto) {
    const nodo = document.createElement(etiqueta);
    if (clase) {
        nodo.className = clase;
    }
    if (texto !== undefined && texto !== null) {
        nodo.textContent = texto;
    }
    return nodo;
}

// Crea un nodo con HTML que arma esta misma página (números y <var>).
// Los textos del usuario o del servidor se pasan antes por escaparHtml.
function crearHtml(etiqueta, clase, html) {
    const nodo = crear(etiqueta, clase);
    nodo.innerHTML = html;
    return nodo;
}

function escaparHtml(texto) {
    return String(texto)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

// tipo: "" (neutro), "ok" o "error". El estado siempre lleva texto, no solo color.
function mostrarMensaje(id, texto, tipo) {
    const parrafo = elemento(id);
    parrafo.textContent = texto;
    parrafo.className = "estado" + (tipo ? " estado--" + tipo : "");
}

// Envía una petición a la API y devuelve { ok, cuerpo }.
async function enviar(url, metodo, datos) {
    const opciones = { method: metodo, headers: { "Content-Type": "application/json" } };
    if (datos !== undefined) {
        opciones.body = JSON.stringify(datos);
    }
    try {
        const respuesta = await fetch(url, opciones);
        const cuerpo = await respuesta.json();
        return { ok: respuesta.ok, cuerpo: cuerpo };
    } catch (error) {
        return { ok: false, cuerpo: { detalle: "No se pudo conectar con el servidor." } };
    }
}


// ---------------------------------------------------------------------------
// Formato de números (único lugar donde se decide cómo se ven)
// ---------------------------------------------------------------------------

// "333061772956016262512640" -> "333 061 772 956 016 262 512 640"
function agruparEntero(texto) {
    return String(texto).replace(/\B(?=(\d{3})+(?!\d))/g, ESPACIO_FINO);
}

// Decimal con coma: 78.1401 -> "78,14"
function decimal(valor, decimales) {
    if (decimales === undefined) {
        decimales = 2;
    }
    return Number(valor).toFixed(decimales).replace(".", ",");
}

function porcentaje(fraccion) {
    return decimal(fraccion * 100, 2) + " %";
}

// Entero GRANDE recibido como texto -> "3,33 × 10<sup>23</sup>".
// Solo cuenta dígitos del texto, nunca lo convierte entero a Number.
function cientifica(texto) {
    texto = String(texto);
    if (texto.length <= 6) {
        return agruparEntero(texto);
    }
    let exponente = texto.length - 1;
    let mantisa = Math.round(Number(texto.substring(0, 4)) / 10) / 100;
    if (mantisa >= 10) {
        mantisa = mantisa / 10;
        exponente = exponente + 1;
    }
    return decimal(mantisa, 2) + " × 10<sup>" + exponente + "</sup>";
}

// Igual que cientifica(), con «≈» cuando se redondea.
function aproximado(texto) {
    texto = String(texto);
    if (texto.length <= 6) {
        return agruparEntero(texto);
    }
    return "≈ " + cientifica(texto);
}

// Velocidades como 100000000000 se leen mejor como 10¹¹.
function potenciaDeDiez(texto) {
    texto = String(texto);
    if (/^10+$/.test(texto) && texto.length > 2) {
        return "10<sup>" + (texto.length - 1) + "</sup>";
    }
    if (texto.length > 6) {
        return cientifica(texto);
    }
    return agruparEntero(texto);
}

// Texto legible del backend ("52770,45 años", "1,66 × 10^5 años") -> HTML.
function legible(texto) {
    if (texto === null || texto === undefined) {
        return "no definido";
    }
    let html = escaparHtml(texto);
    html = html.replace(/\d{4,}/g, agruparEntero);
    html = html.replace(/ × 10\^(-?\d+)/g, " × 10<sup>$1</sup>");
    return html;
}

// Segundos en notación del backend ("3.33062E+12") -> "3,33 × 10<sup>12</sup> s"
function segundos(texto) {
    if (texto === null || texto === undefined) {
        return "no definido";
    }
    const partes = String(texto).toUpperCase().split("E");
    const exponente = partes.length > 1 ? parseInt(partes[1], 10) : 0;
    if (exponente >= -3 && exponente <= 4) {
        const partes = decimal(Number(texto), 2).split(",");
        return agruparEntero(partes[0]) + "," + partes[1] + " s";
    }
    return decimal(Number(partes[0]), 2) + " × 10<sup>" + exponente + "</sup> s";
}

// Segundos -> unidad legible (lo usa el historial, que guarda segundos).
function duracion(textoSegundos) {
    if (textoSegundos === null || textoSegundos === undefined) {
        return "—";
    }
    const valor = Number(textoSegundos);
    const unidades = [["años", 31557600], ["días", 86400], ["horas", 3600], ["minutos", 60], ["segundos", 1]];
    let elegida = unidades[unidades.length - 1];
    for (const unidad of unidades) {
        if (valor >= unidad[1]) {
            elegida = unidad;
            break;
        }
    }
    const cantidad = valor / elegida[1];
    if (cantidad >= 1e6) {
        const exponente = Math.floor(Math.log10(cantidad));
        const mantisa = cantidad / Math.pow(10, exponente);
        return decimal(mantisa, 2) + " × 10<sup>" + exponente + "</sup> " + elegida[0];
    }
    const partes = decimal(cantidad, 2).split(",");
    return agruparEntero(partes[0]) + "," + partes[1] + " " + elegida[0];
}

// «≈ 1,6 × 10¹² ×» a partir de la diferencia de log10 que envía el backend.
function razonDesdeLogaritmos(logA, logB) {
    if (logA === null || logB === null) {
        return "—";
    }
    const diferencia = logB - logA;
    if (Math.abs(diferencia) < 0.005) {
        return "igual";
    }
    const exponente = Math.abs(diferencia);
    const palabra = diferencia > 0 ? "más" : "menos";
    if (exponente < 6) {
        const veces = Math.pow(10, exponente);
        const partes = decimal(veces, veces < 100 ? 2 : 0).split(",");
        const texto = agruparEntero(partes[0]) + (partes.length > 1 ? "," + partes[1] : "");
        return "≈ " + texto + " × " + palabra;
    }
    const entero = Math.floor(exponente);
    const mantisa = Math.pow(10, exponente - entero);
    return "≈ " + decimal(mantisa, 1) + " × 10<sup>" + entero + "</sup> × " + palabra;
}

function nombreClase(nombre) {
    return NOMBRES_CLASES[nombre] || nombre;
}

function listaClases(nombres) {
    if (nombres.length === 0) {
        return "ninguna";
    }
    return nombres.map(nombreClase).join(", ");
}

function textoPerfil(valor) {
    for (const perfil of PERFILES) {
        if (valor && valor.indexOf(perfil.valor) === 0) {
            return perfil.texto;
        }
    }
    return "personalizado";
}


// ---------------------------------------------------------------------------
// Barras de texto (█░) con escala lineal real
// ---------------------------------------------------------------------------

// frac en [0, 1]; n caracteres de ancho
function barraBloques(nodo, fraccion, n) {
    if (n === undefined) {
        n = ANCHO_BARRA;
    }
    let llenos = Math.round(fraccion * n);
    if (llenos < 0) {
        llenos = 0;
    }
    if (llenos > n) {
        llenos = n;
    }
    nodo.innerHTML = "█".repeat(llenos) + '<span class="vacio">' + "░".repeat(n - llenos) + "</span>";
}

// Coloca cada marca en su columna real (no equiespaciada).
function escalaTexto(nodo, marcas, maximo, n) {
    if (n === undefined) {
        n = ANCHO_BARRA;
    }
    const fila = [];
    for (let i = 0; i < n; i++) {
        fila.push(" ");
    }
    for (const valor of marcas) {
        const texto = String(valor);
        let columna = Math.round((valor / maximo) * n);
        if (valor === maximo) {
            columna = columna - texto.length;
        }
        if (columna > n - texto.length) {
            columna = n - texto.length;
        }
        if (columna < 0) {
            columna = 0;
        }
        for (let i = 0; i < texto.length; i++) {
            fila[columna + i] = texto[i];
        }
    }
    nodo.textContent = fila.join("");
}

function crearBarra(fraccion, claseExtra) {
    const barra = crear("pre", "barra" + (claseExtra ? " " + claseExtra : ""));
    barra.setAttribute("aria-hidden", "true");
    barraBloques(barra, fraccion);
    return barra;
}

// Medidor de entropía: texto con el valor + barra + escala 0..128 bits.
function crearMedidor(bits, clasificacion) {
    const caja = crear("div", "medidor");
    caja.appendChild(crearHtml("p", "medidor__texto",
        "entropía <var>H</var> = log₂<var>N</var> = <b class=\"cifra-acento\">" + decimal(bits) + " bits</b> · "
        + escaparHtml(clasificacion.toLowerCase())));
    caja.appendChild(crearBarra(Math.min(bits / 128, 1)));
    const escala = crear("pre", "escala");
    escala.setAttribute("aria-hidden", "true");
    escalaTexto(escala, MARCAS_ENTROPIA, 128);
    caja.appendChild(escala);
    caja.appendChild(crear("p", "comentario", "clasificación educativa; la escala de la barra es lineal hasta 128 bits."));
    return caja;
}

// Válidas frente a descartadas, como barra de bloques con su texto.
function crearProporcion(fraccion, validas, descartadas) {
    const caja = crear("div", "medidor");
    caja.appendChild(crearHtml("p", "medidor__texto",
        "válidas <b class=\"cifra-acento\">" + aproximado(validas) + "</b> · descartadas "
        + aproximado(descartadas) + " · " + porcentaje(fraccion) + " válidas"));
    caja.appendChild(crearBarra(fraccion));
    return caja;
}

// Fila clave ......... valor
function crearKV(claveHtml, valorHtml, claseValor) {
    const fila = crear("div", "kv");
    fila.appendChild(crearHtml("span", "", claveHtml));
    fila.appendChild(crear("span", "kv__guia"));
    fila.appendChild(crearHtml("b", "kv__valor" + (claseValor ? " " + claseValor : ""), valorHtml));
    return fila;
}

// Valor exacto plegable con botón de copia.
function crearExacto(texto, id) {
    const detalles = crear("details", "exacto");
    detalles.appendChild(crear("summary", "", "valor exacto · " + texto.length + " dígitos"));
    const salida = crear("output", "numero-largo", agruparEntero(texto));
    salida.id = id;
    salida.dataset.valor = texto;
    detalles.appendChild(salida);
    const boton = crear("button", "btn btn--texto", "[ copiar valor ]");
    boton.type = "button";
    boton.addEventListener("click", function () {
        copiarTexto(texto, boton, "[ copiar valor ]");
    });
    detalles.appendChild(boton);
    return detalles;
}

async function copiarTexto(texto, boton, textoOriginal) {
    const estado = elemento("estado-copia");
    try {
        await navigator.clipboard.writeText(texto);
        boton.textContent = "[ copiada ✓ ]";
        estado.textContent = "Copiado al portapapeles.";
    } catch (error) {
        boton.textContent = "[ no se pudo copiar ]";
        estado.textContent = "No se pudo copiar. Seleccione el texto manualmente.";
    }
    setTimeout(function () {
        boton.textContent = textoOriginal;
        estado.textContent = "";
    }, 2000);
}


// ---------------------------------------------------------------------------
// Formulario de escenario (se reutiliza en todas las pestañas)
// ---------------------------------------------------------------------------

// Botón de opción de texto: «no  permitida  [obligatoria]»
function crearOpcion(texto, valor, marcado) {
    const boton = crear("button", "op", texto);
    boton.type = "button";
    boton.dataset.valor = valor;
    boton.setAttribute("aria-pressed", marcado ? "true" : "false");
    return boton;
}

// Fila con varias opciones excluyentes. El valor elegido queda en data-estado.
function crearFilaOpciones(id, nombreHtml, etiquetaAccesible, opciones, elegido) {
    const fila = crear("div", "clase");
    fila.id = id;
    fila.setAttribute("role", "group");
    fila.setAttribute("aria-label", etiquetaAccesible);
    fila.dataset.estado = elegido;
    fila.appendChild(crearHtml("span", "clase__nombre", nombreHtml));
    for (const opcion of opciones) {
        fila.appendChild(crearOpcion(opcion[1], opcion[0], opcion[0] === elegido));
    }
    return fila;
}

function elegirOpcion(fila, valor) {
    fila.dataset.estado = valor;
    for (const boton of fila.querySelectorAll(".op")) {
        boton.setAttribute("aria-pressed", boton.dataset.valor === valor ? "true" : "false");
    }
}

function crearFormulario(prefijo, opciones) {
    const contenedor = elemento("formulario-" + prefijo);
    contenedor.innerHTML = "";
    contenedor.className = "formulario";

    // Longitud n
    const campoLongitud = crear("div", "campo campo--linea");
    campoLongitud.appendChild(crearHtml("label", "", "longitud <var>n</var>"));
    campoLongitud.firstChild.htmlFor = prefijo + "-longitud";
    const longitud = crear("input");
    longitud.type = "number";
    longitud.id = prefijo + "-longitud";
    longitud.min = "1";
    longitud.max = "1000";
    longitud.value = opciones.longitud;
    campoLongitud.appendChild(longitud);
    contenedor.appendChild(campoLongitud);

    // Clases: modo predefinidas o personalizadas
    const grupo = crear("fieldset", "campo");
    grupo.appendChild(crear("legend", "ayuda", "clases de caracteres"));
    grupo.appendChild(crearFilaOpciones(prefijo + "-modo", "modo", "Tipo de clases",
        [["predefinidas", "predefinidas"], ["personalizadas", "personalizadas"]], "predefinidas"));

    const predefinidas = crear("div");
    predefinidas.id = prefijo + "-predefinidas";
    for (const clase of CLASES) {
        let estado = "no";
        if (opciones.permitidas.includes(clase.nombre)) {
            estado = "permitida";
        }
        if (opciones.obligatorias.includes(clase.nombre)) {
            estado = "obligatoria";
        }
        predefinidas.appendChild(crearFilaOpciones(prefijo + "-clase-" + clase.nombre,
            escaparHtml(clase.etiqueta) + " <small>" + clase.cantidad + "</small>",
            clase.texto + " (" + clase.cantidad + " caracteres)",
            [["no", "no"], ["permitida", "permitida"], ["obligatoria", "obligatoria"]], estado));
    }
    grupo.appendChild(predefinidas);

    const personalizadas = crear("div");
    personalizadas.id = prefijo + "-personalizadas";
    personalizadas.hidden = true;
    for (let fila = 1; fila <= FILAS_PERSONALIZADAS; fila++) {
        const filaClase = crearFilaOpciones(prefijo + "-fila-" + fila, "<var>C</var><sub>" + fila + "</sub>",
            "Clase C" + fila, [["permitida", "permitida"], ["obligatoria", "obligatoria"]], "permitida");
        const texto = crear("input");
        texto.type = "text";
        texto.id = prefijo + "-texto-" + fila;
        texto.placeholder = "p. ej. ab";
        texto.setAttribute("aria-label", "Caracteres de la clase C" + fila);
        filaClase.insertBefore(texto, filaClase.children[1]);
        personalizadas.appendChild(filaClase);
    }
    personalizadas.appendChild(crear("p", "ayuda", "sin repetir caracteres entre clases; las filas vacías no cuentan."));
    grupo.appendChild(personalizadas);
    contenedor.appendChild(grupo);

    // Perfil de atacante y velocidad r
    if (opciones.conVelocidad) {
        const campoPerfil = crear("div", "campo");
        const etiquetaPerfil = crear("label", "", "atacante hipotético");
        etiquetaPerfil.htmlFor = prefijo + "-perfil";
        campoPerfil.appendChild(etiquetaPerfil);
        const selector = crear("select");
        selector.id = prefijo + "-perfil";
        for (const perfil of PERFILES) {
            const opcion = crear("option", "", perfil.texto);
            opcion.value = perfil.valor;
            const r = velocidadesPerfil[perfil.valor];
            if (r !== undefined) {
                opcion.textContent = perfil.texto + " · " + textoPotencia(String(r)) + "/s";
            }
            selector.appendChild(opcion);
        }
        const personalizada = crear("option", "", "personalizada…");
        personalizada.value = "personalizado";
        selector.appendChild(personalizada);
        selector.value = opciones.perfil || "offline_rapido";
        campoPerfil.appendChild(selector);
        contenedor.appendChild(campoPerfil);

        const campoVelocidad = crear("div", "campo");
        const etiquetaVelocidad = crearHtml("label", "", "velocidad <var>r</var> (intentos/s)");
        etiquetaVelocidad.htmlFor = prefijo + "-velocidad";
        campoVelocidad.appendChild(etiquetaVelocidad);
        const velocidad = crear("input");
        velocidad.type = "text";
        velocidad.inputMode = "numeric";
        velocidad.id = prefijo + "-velocidad";
        velocidad.value = "1000";
        velocidad.setAttribute("aria-describedby", prefijo + "-ayuda-velocidad");
        campoVelocidad.appendChild(velocidad);
        const ayuda = crear("p", "ayuda");
        ayuda.id = prefijo + "-ayuda-velocidad";
        campoVelocidad.appendChild(ayuda);
        contenedor.appendChild(campoVelocidad);

        selector.addEventListener("change", function () {
            actualizarVelocidad(prefijo, true);
        });
        actualizarVelocidad(prefijo, false);
    }

    // Clic en las opciones de texto
    contenedor.addEventListener("click", function (evento) {
        const boton = evento.target.closest(".op");
        if (!boton) {
            return;
        }
        const fila = boton.closest(".clase");
        if (fila.id === prefijo + "-modo") {
            mostrarModo(prefijo, boton.dataset.valor);
        } else {
            elegirOpcion(fila, boton.dataset.valor);
        }
        if (opciones.alCambiar) {
            opciones.alCambiar();
        }
    });

    // Al editar, se quita la marca de error del campo longitud.
    contenedor.addEventListener("input", function () {
        longitud.removeAttribute("aria-invalid");
    });

    // Cálculo en vivo: cualquier cambio del formulario avisa a la pestaña.
    if (opciones.alCambiar) {
        contenedor.addEventListener("input", opciones.alCambiar);
        contenedor.addEventListener("change", opciones.alCambiar);
    }
}

// 11 -> "¹¹" (para textos planos, donde no se puede usar <sup>)
function superindice(numero) {
    const cifras = "⁰¹²³⁴⁵⁶⁷⁸⁹";
    let texto = "";
    for (const cifra of String(numero)) {
        texto += cifras[Number(cifra)];
    }
    return texto;
}

// «10¹¹» para las opciones del selector (texto plano, sin HTML).
function textoPotencia(texto) {
    if (/^10+$/.test(texto) && texto.length > 2) {
        return "10" + superindice(texto.length - 1);
    }
    return agruparEntero(texto);
}

// Con un perfil, r se muestra en solo lectura; solo «personalizada…» permite editarla.
function actualizarVelocidad(prefijo, enfocar) {
    const perfil = elemento(prefijo + "-perfil").value;
    const campo = elemento(prefijo + "-velocidad");
    const ayuda = elemento(prefijo + "-ayuda-velocidad");
    if (perfil === "personalizado") {
        campo.readOnly = false;
        campo.value = campo.value.replace(/\s/g, "");
        ayuda.textContent = "valor hipotético escrito por ti.";
        if (enfocar) {
            campo.focus();
            campo.select();
        }
    } else {
        campo.readOnly = true;
        const r = velocidadesPerfil[perfil];
        campo.value = r === undefined ? "" : agruparEntero(String(r));
        ayuda.textContent = "tomada del perfil. elige «personalizada…» para editarla.";
    }
}

function modoActual(prefijo) {
    return elemento(prefijo + "-modo").dataset.estado;
}

function mostrarModo(prefijo, modo) {
    elegirOpcion(elemento(prefijo + "-modo"), modo);
    elemento(prefijo + "-predefinidas").hidden = modo !== "predefinidas";
    elemento(prefijo + "-personalizadas").hidden = modo !== "personalizadas";
}

function leerEscenario(prefijo, conVelocidad) {
    const escenario = {
        longitud: parseInt(elemento(prefijo + "-longitud").value, 10),
        clases: [],
        obligatorias: [],
        clases_personalizadas: [],
    };

    if (modoActual(prefijo) === "personalizadas") {
        for (let fila = 1; fila <= FILAS_PERSONALIZADAS; fila++) {
            const texto = elemento(prefijo + "-texto-" + fila).value;
            escenario.clases_personalizadas.push(texto);
            if (texto !== "" && elemento(prefijo + "-fila-" + fila).dataset.estado === "obligatoria") {
                escenario.obligatorias.push("C" + fila);
            }
        }
    } else {
        for (const clase of CLASES) {
            const estado = elemento(prefijo + "-clase-" + clase.nombre).dataset.estado;
            if (estado !== "no") {
                escenario.clases.push(clase.nombre);
            }
            if (estado === "obligatoria") {
                escenario.obligatorias.push(clase.nombre);
            }
        }
    }

    if (conVelocidad) {
        escenario.perfil = elemento(prefijo + "-perfil").value;
        escenario.velocidad = elemento(prefijo + "-velocidad").value.replace(/\s/g, "");
    }
    if (isNaN(escenario.longitud)) {
        escenario.longitud = 0;
    }
    return escenario;
}

// Ejemplo clásico del anteproyecto: A = {a,b,0,1,!}, n = 3,
// obligatorias {a,b} y {0,1}. Resultado esperado: 72.
function cargarEjemplo72(prefijo) {
    elemento(prefijo + "-longitud").value = 3;
    elemento(prefijo + "-longitud").removeAttribute("aria-invalid");
    mostrarModo(prefijo, "personalizadas");
    const textos = ["ab", "01", "!", ""];
    const estados = ["obligatoria", "obligatoria", "permitida", "permitida"];
    for (let fila = 1; fila <= FILAS_PERSONALIZADAS; fila++) {
        elemento(prefijo + "-texto-" + fila).value = textos[fila - 1];
        elegirOpcion(elemento(prefijo + "-fila-" + fila), estados[fila - 1]);
    }
    if (elemento(prefijo + "-perfil")) {
        elemento(prefijo + "-perfil").value = "personalizado";
        elemento(prefijo + "-velocidad").value = "1000";
        actualizarVelocidad(prefijo, false);
    }
}

// Marca el campo longitud cuando la configuración es imposible.
function marcarLongitud(prefijo, invalida, idAviso) {
    const campo = elemento(prefijo + "-longitud");
    if (invalida) {
        campo.setAttribute("aria-invalid", "true");
        if (idAviso) {
            campo.setAttribute("aria-describedby", idAviso);
        }
    } else {
        campo.removeAttribute("aria-invalid");
        campo.removeAttribute("aria-describedby");
    }
}

function textoImposible(escenario) {
    const cantidad = escenario.obligatorias.length;
    return "configuración imposible: hay " + cantidad + " clases obligatorias y la longitud es "
        + escenario.longitud + ". aumenta n a " + cantidad + " o más, o quita una obligatoria.";
}


// ---------------------------------------------------------------------------
// Pestañas y tema
// ---------------------------------------------------------------------------

function cambiarPestana(seccion) {
    for (const boton of document.querySelectorAll('[role="tab"]')) {
        const activa = boton.dataset.seccion === seccion;
        boton.setAttribute("aria-selected", activa ? "true" : "false");
        boton.tabIndex = activa ? 0 : -1;
    }
    for (const panel of document.querySelectorAll('[role="tabpanel"]')) {
        panel.hidden = panel.id !== "seccion-" + seccion;
    }
    if (seccion === "historial") {
        cargarHistorial();
    }
}

// Flechas ← →, Inicio y Fin entre pestañas.
function moverConTeclado(evento) {
    const pestanas = Array.from(document.querySelectorAll('[role="tab"]'));
    const actual = pestanas.indexOf(evento.currentTarget);
    let siguiente = -1;
    if (evento.key === "ArrowRight") {
        siguiente = (actual + 1) % pestanas.length;
    } else if (evento.key === "ArrowLeft") {
        siguiente = (actual - 1 + pestanas.length) % pestanas.length;
    } else if (evento.key === "Home") {
        siguiente = 0;
    } else if (evento.key === "End") {
        siguiente = pestanas.length - 1;
    }
    if (siguiente >= 0) {
        evento.preventDefault();
        pestanas[siguiente].focus();
        cambiarPestana(pestanas[siguiente].dataset.seccion);
    }
}

function temaActual() {
    const raiz = document.documentElement;
    if (raiz.dataset.tema) {
        return raiz.dataset.tema;
    }
    return window.matchMedia("(prefers-color-scheme: light)").matches ? "claro" : "oscuro";
}

function pintarBotonTema() {
    const boton = elemento("btn-tema");
    const tema = temaActual();
    boton.textContent = "[ tema: " + tema + " ]";
    boton.setAttribute("aria-pressed", tema === "claro" ? "true" : "false");
}

function cambiarTema() {
    const nuevo = temaActual() === "claro" ? "oscuro" : "claro";
    document.documentElement.dataset.tema = nuevo;
    try {
        localStorage.setItem("tema", nuevo);
    } catch (error) {
        // Sin almacenamiento local el tema dura solo esta visita.
    }
    pintarBotonTema();
    document.dispatchEvent(new Event("temacambiado"));
}


// ---------------------------------------------------------------------------
// [1] Generador
// ---------------------------------------------------------------------------

async function generar() {
    const escenario = leerEscenario("generador", false);
    const aviso = elemento("error-generador");
    mostrarMensaje("mensaje-generador", "generando…", "");
    const resultado = await enviar("/api/generar", "POST", escenario);
    const indicador = elemento("indicador-generador");

    if (!resultado.ok) {
        elemento("contrasena-generada").textContent = "—";
        elemento("boton-copiar").disabled = true;
        elemento("boton-otra").disabled = true;
        indicador.hidden = true;
        mostrarMensaje("mensaje-generador", "", "");
        const imposible = resultado.cuerpo.detalle.indexOf("obligatorias") >= 0
            && escenario.obligatorias.length > escenario.longitud;
        aviso.textContent = imposible ? textoImposible(escenario) : resultado.cuerpo.detalle;
        aviso.hidden = false;
        marcarLongitud("generador", imposible, "error-generador");
        return;
    }
    aviso.hidden = true;
    marcarLongitud("generador", false);

    const r = resultado.cuerpo;
    const caja = elemento("contrasena-generada");
    caja.textContent = r.contrasena;
    caja.classList.remove("aparece");
    void caja.offsetWidth;          // reinicia la animación
    caja.classList.add("aparece");
    elemento("boton-copiar").disabled = false;
    elemento("boton-otra").disabled = false;
    mostrarMensaje("mensaje-generador", "", "");

    indicador.innerHTML = "";
    indicador.hidden = false;
    indicador.appendChild(crearMedidor(r.entropia_bits, r.clasificacion_educativa));
    const datos = crear("div");
    datos.appendChild(crearKV("alfabeto <var>q</var>", String(r.tamano_alfabeto)));
    datos.appendChild(crearKV("válidas <var>N</var>", aproximado(r.total_contrasenas)));
    datos.appendChild(crearKV("cadenas probadas", String(r.cadenas_probadas)));
    datos.appendChild(crearKV("aceptación esperada <var>N</var>/<var>q</var><sup><var>n</var></sup>",
        porcentaje(r.fraccion_validas)));
    indicador.appendChild(datos);
}

function copiarContrasena() {
    copiarTexto(elemento("contrasena-generada").textContent, elemento("boton-copiar"), "[ copiar ]");
}


// ---------------------------------------------------------------------------
// [2] Calculadora
// ---------------------------------------------------------------------------

function mostrarResultados(r, escenario) {
    const contenedor = elemento("resultados-calculadora");
    contenedor.innerHTML = "";

    if (r.entropia_bits === null) {
        const aviso = crear("p", "aviso aviso--error", textoImposible(escenario));
        aviso.id = "error-calculadora";
        aviso.setAttribute("role", "alert");
        contenedor.appendChild(aviso);
        marcarLongitud("calculadora", true, "error-calculadora");
        contenedor.appendChild(crearKV("válidas <var>N</var>", "0"));
        contenedor.appendChild(crear("p", "comentario", "sin contraseñas válidas, la entropía y los tiempos no están definidos."));
        return;
    }
    marcarLongitud("calculadora", false);

    // Cifra principal: tiempo esperado
    const hero = crear("div");
    hero.appendChild(crearHtml("p", "hero__etiqueta",
        "tiempo esperado (<var>N</var>+1)/2<var>r</var>"));
    // «… años (≈ 382 veces la edad del universo)»: la nota entre paréntesis va debajo.
    const partesTiempo = r.tiempo_esperado_legible.split(" (");
    hero.appendChild(crearHtml("p", "hero__valor", legible(partesTiempo[0])));
    let detalle = "con <var>r</var> = " + potenciaDeDiez(r.velocidad_intentos_segundo) + " intentos/s · perfil "
        + escaparHtml(textoPerfil(r.perfil_ataque));
    if (partesTiempo.length > 1) {
        detalle = legible("(" + partesTiempo[1]) + "<br>" + detalle;
    }
    hero.appendChild(crearHtml("p", "hero__detalle", detalle));
    contenedor.appendChild(hero);

    contenedor.appendChild(crearMedidor(r.entropia_bits, r.clasificacion_educativa));

    const datos = crear("div");
    datos.appendChild(crearKV("alfabeto <var>q</var>", String(r.tamano_alfabeto)));
    datos.appendChild(crearKV("longitud <var>n</var>", String(r.longitud)));
    datos.appendChild(crearKV("total <var>q</var><sup><var>n</var></sup>", aproximado(r.total_sin_restricciones)));
    datos.appendChild(crearKV("válidas <var>N</var> (inclusión-exclusión)", aproximado(r.total_contrasenas), "cifra-acento"));
    if (r.total_contrasenas.length > 6) {
        datos.appendChild(crearExacto(r.total_contrasenas, "n-exacto"));
    }
    datos.appendChild(crearKV("válidas / total", porcentaje(r.fraccion_validas)));
    datos.appendChild(crearKV("peor caso <var>N</var>/<var>r</var>", legible(r.tiempo_maximo_legible)));
    datos.appendChild(crearKV("tiempo esperado en segundos", segundos(r.tiempo_esperado_segundos)));
    datos.appendChild(crearKV("con <var>r</var> × 100 (margen conservador)", legible(r.tiempo_esperado_v100_legible)));
    contenedor.appendChild(datos);

    contenedor.appendChild(crearProporcion(r.fraccion_validas, r.total_contrasenas, r.total_descartadas));
}

async function calcular() {
    const escenario = leerEscenario("calculadora", true);
    mostrarMensaje("mensaje-guardar", "", "");
    const resultado = await enviar("/api/calcular", "POST", escenario);

    if (!resultado.ok) {
        mostrarMensaje("mensaje-calculadora", resultado.cuerpo.detalle, "error");
        elemento("boton-guardar").disabled = true;
        return;
    }
    mostrarMensaje("mensaje-calculadora", "", "");
    mostrarResultados(resultado.cuerpo, escenario);
    ultimoEscenarioCalculado = escenario;
    elemento("boton-guardar").disabled = !historialDisponible;
}

// Espera un momento después del último cambio para no saturar la API.
function calcularEnVivo() {
    clearTimeout(temporizadorEnVivo);
    temporizadorEnVivo = setTimeout(calcular, 350);
}

async function guardarExperimento() {
    if (ultimoEscenarioCalculado === null) {
        return;
    }
    const resultado = await enviar("/api/historial", "POST", ultimoEscenarioCalculado);
    if (resultado.ok) {
        mostrarMensaje("mensaje-guardar", "experimento guardado con id " + resultado.cuerpo.id + ".", "ok");
    } else {
        mostrarMensaje("mensaje-guardar", resultado.cuerpo.detalle, "error");
        await comprobarHistorial();
    }
}

// ¿Responde PostgreSQL? Deshabilita «guardar» con su motivo si no.
async function comprobarHistorial() {
    const resultado = await enviar("/api/historial", "GET");
    historialDisponible = resultado.ok;
    const boton = elemento("boton-guardar");
    if (historialDisponible) {
        elemento("ayuda-guardar").textContent = "";
        boton.disabled = ultimoEscenarioCalculado === null;
    } else {
        elemento("ayuda-guardar").textContent = "no disponible: postgresql no responde.";
        boton.disabled = true;
    }
    return resultado;
}


// ---------------------------------------------------------------------------
// [3] Inclusión-exclusión paso a paso
// ---------------------------------------------------------------------------

let filtroCadenas = "todas";
let ultimaEnumeracion = null;
let temporizadorPasos = null;

function textoSubconjunto(subconjunto) {
    if (subconjunto.length === 0) {
        return "∅";
    }
    return "{" + subconjunto.join(", ") + "}";
}

// "5^3 - 3^3" -> "5<sup>3</sup> − 3<sup>3</sup>"
function expresionHtml(texto) {
    return escaparHtml(texto)
        .replace(/\^(\d+)/g, "<sup>$1</sup>")
        .split(" - ").join(" − ");
}

function filaTabla(tabla, celdas, encabezado, numericas) {
    const fila = document.createElement("tr");
    for (let i = 0; i < celdas.length; i++) {
        let celda;
        if (encabezado) {
            celda = document.createElement("th");
            celda.scope = "col";
        } else {
            celda = document.createElement("td");
        }
        celda.innerHTML = celdas[i];
        if (numericas && numericas.includes(i)) {
            celda.className = "num";
        }
        fila.appendChild(celda);
    }
    tabla.appendChild(fila);
    return fila;
}

function dibujarPasos(d) {
    const tabla = elemento("tabla-pasos");
    tabla.innerHTML = "";
    const cabecera = document.createElement("thead");
    filaTabla(cabecera, ["paso", "subconjunto <var>J</var>", "|<var>J</var>|", "signo",
        "<var>q</var> − Σ<var>c</var><sub><var>j</var></sub>", "término", "suma acumulada"], true, [0, 2, 3, 4, 5, 6]);
    tabla.appendChild(cabecera);
    const cuerpo = document.createElement("tbody");
    for (let i = 0; i < d.pasos.length; i++) {
        const paso = d.pasos[i];
        const signo = paso.signo === "+" ? "+" : "−";
        const fila = filaTabla(cuerpo, [
            String(i + 1),
            escaparHtml(textoSubconjunto(paso.subconjunto)),
            String(paso.tamano_subconjunto),
            signo + "1",
            d.tamano_alfabeto + " − " + paso.caracteres_prohibidos + " = " + paso.caracteres_disponibles,
            signo + " " + paso.caracteres_disponibles + "<sup>" + d.longitud + "</sup> = " + signo + " " + aproximado(paso.termino),
            aproximado(paso.acumulado),
        ], false, [0, 2, 3, 4, 5, 6]);
        fila.className = "fila-paso";
        fila.id = "paso-" + i;
    }
    tabla.appendChild(cuerpo);
}

async function verDesglose() {
    const escenario = leerEscenario("inclusion", false);
    const resultado = await enviar("/api/inclusion-exclusion", "POST", escenario);
    if (!resultado.ok) {
        mostrarMensaje("mensaje-inclusion", resultado.cuerpo.detalle, "error");
        elemento("tarjeta-pasos").hidden = true;
        elemento("tarjeta-enumeracion").hidden = true;
        elemento("expresion-inclusion").hidden = true;
        elemento("barra-inclusion").innerHTML = "";
        elemento("boton-reproducir").disabled = true;
        return;
    }
    const d = resultado.cuerpo;
    if (d.total_contrasenas === "0") {
        mostrarMensaje("mensaje-inclusion", textoImposible(escenario), "error");
        marcarLongitud("inclusion", true, "mensaje-inclusion");
    } else {
        mostrarMensaje("mensaje-inclusion", d.cantidad_subconjuntos + " subconjuntos de K (2"
            + superindice(d.cantidad_obligatorias) + ").", "");
        marcarLongitud("inclusion", false);
    }

    // Instancia numérica, por ejemplo N = 5³ − 3³ − 3³ + 1³ = 72
    const expresion = elemento("expresion-inclusion");
    let textoExpresion = expresionHtml(d.expresion);
    if (d.pasos.length > 8) {
        textoExpresion = "(" + d.pasos.length + " términos)";
    }
    expresion.innerHTML = "<var>N</var> = " + textoExpresion + " = " + aproximado(d.total_contrasenas);
    expresion.hidden = false;

    const barra = elemento("barra-inclusion");
    barra.innerHTML = "";
    barra.appendChild(crearProporcion(d.fraccion_validas, d.total_contrasenas, d.total_descartadas));

    dibujarPasos(d);
    elemento("tarjeta-pasos").hidden = false;
    elemento("boton-reproducir").disabled = false;

    await mostrarEnumeracion(escenario);
}

// Muestra las filas una por una, como si se hiciera la suma a mano.
function reproducirPasos() {
    const filas = document.querySelectorAll("#tabla-pasos .fila-paso");
    clearInterval(temporizadorPasos);
    for (const fila of filas) {
        fila.hidden = true;
        fila.classList.remove("resaltada");
    }
    let indice = 0;
    elemento("boton-reproducir").disabled = true;
    temporizadorPasos = setInterval(function () {
        if (indice > 0) {
            filas[indice - 1].classList.remove("resaltada");
        }
        if (indice >= filas.length) {
            clearInterval(temporizadorPasos);
            elemento("boton-reproducir").disabled = false;
            return;
        }
        filas[indice].hidden = false;
        filas[indice].classList.add("resaltada");
        indice++;
    }, 900);
}

async function mostrarEnumeracion(escenario) {
    const tarjeta = elemento("tarjeta-enumeracion");
    const resultado = await enviar("/api/enumerar", "POST", escenario);
    tarjeta.hidden = false;
    if (!resultado.ok) {
        ultimaEnumeracion = null;
        elemento("nota-enumeracion").textContent = resultado.cuerpo.detalle;
        elemento("rejilla-cadenas").innerHTML = "";
        return;
    }
    ultimaEnumeracion = resultado.cuerpo;
    const e = ultimaEnumeracion;
    elemento("nota-enumeracion").textContent = "se recorrieron las " + e.total_cadenas
        + " cadenas (cada k de 0 a qⁿ − 1 escrito en base q): válidas " + e.validas
        + " · descartadas " + e.descartadas
        + ". el conteo coincide con la inclusión-exclusión. pasa el ratón o el foco por una descartada para ver qué clase le falta.";
    dibujarCadenas();
}

function dibujarCadenas() {
    const lista = elemento("rejilla-cadenas");
    lista.innerHTML = "";
    if (ultimaEnumeracion === null) {
        return;
    }
    for (const item of ultimaEnumeracion.cadenas) {
        if (filtroCadenas === "validas" && !item.valida) {
            continue;
        }
        if (filtroCadenas === "descartadas" && item.valida) {
            continue;
        }
        const cadena = crear("li", "cadena " + (item.valida ? "cadena--valida" : "cadena--descartada"), item.cadena);
        cadena.title = "k = " + item.indice;
        if (item.valida) {
            cadena.setAttribute("aria-label", item.cadena + ", válida");
        } else {
            const faltan = item.clases_faltantes.join(", ");
            cadena.tabIndex = 0;
            cadena.dataset.falta = faltan;
            cadena.setAttribute("aria-label", item.cadena + ", descartada: falta " + faltan);
        }
        lista.appendChild(cadena);
    }
}

function cambiarFiltro(evento) {
    filtroCadenas = evento.currentTarget.dataset.filtro;
    for (const boton of document.querySelectorAll(".filtro")) {
        boton.setAttribute("aria-pressed", boton.dataset.filtro === filtroCadenas ? "true" : "false");
    }
    dibujarCadenas();
}


// ---------------------------------------------------------------------------
// [4] Comparador
// ---------------------------------------------------------------------------

function filaComparacion(cuerpo, nombreHtml, valorA, valorB, diferencia) {
    const fila = document.createElement("tr");
    const encabezado = document.createElement("th");
    encabezado.scope = "row";
    encabezado.innerHTML = nombreHtml;
    fila.appendChild(encabezado);
    const celdas = [valorA, valorB, diferencia || ""];
    for (let i = 0; i < celdas.length; i++) {
        const celda = crearHtml("td", i === 2 ? "delta" : "", celdas[i]);
        fila.appendChild(celda);
    }
    cuerpo.appendChild(fila);
}

function textoBits(bits) {
    return bits === null ? "no definida" : decimal(bits) + " bits";
}

function diferenciaBits(a, b) {
    if (a === null || b === null) {
        return "—";
    }
    const diferencia = b - a;
    return (diferencia >= 0 ? "+" : "−") + " " + decimal(Math.abs(diferencia)) + " bits";
}

// Barra de una serie: «a ████░░░ 37,60 bits»
function filaBarra(contenedor, serie, fraccion, valorHtml, conEscala) {
    const fila = crear("div", "barra-fila");
    fila.appendChild(crear("span", "barra-fila__nombre nombre-" + serie, serie));
    fila.appendChild(crearBarra(fraccion, "barra--s barra--" + serie));
    fila.appendChild(crearHtml("span", "barra-fila__valor", valorHtml));
    contenedor.appendChild(fila);
    if (conEscala) {
        const filaEscala = crear("div", "barra-fila");
        filaEscala.appendChild(crear("span", "barra-fila__nombre"));
        const escala = crear("pre", "escala escala--s");
        escala.setAttribute("aria-hidden", "true");
        escalaTexto(escala, MARCAS_ENTROPIA, 128);
        filaEscala.appendChild(escala);
        contenedor.appendChild(filaEscala);
    }
}

async function comparar() {
    const datos = {
        escenario_a: leerEscenario("a", true),
        escenario_b: leerEscenario("b", true),
    };
    const resultado = await enviar("/api/comparar", "POST", datos);
    if (!resultado.ok) {
        mostrarMensaje("mensaje-comparador", resultado.cuerpo.detalle, "error");
        elemento("tarjeta-comparacion").hidden = true;
        return;
    }
    mostrarMensaje("mensaje-comparador", "", "");

    const a = resultado.cuerpo.escenario_a;
    const b = resultado.cuerpo.escenario_b;
    const tabla = elemento("tabla-comparacion");
    tabla.innerHTML = "";
    const cabecera = document.createElement("thead");
    filaTabla(cabecera, ["", "escenario a", "escenario b", "b frente a a"], true);
    tabla.appendChild(cabecera);
    const cuerpo = document.createElement("tbody");
    filaComparacion(cuerpo, "longitud <var>n</var>", String(a.longitud), String(b.longitud));
    filaComparacion(cuerpo, "clases", escaparHtml(listaClases(a.clases_seleccionadas)), escaparHtml(listaClases(b.clases_seleccionadas)));
    filaComparacion(cuerpo, "obligatorias", escaparHtml(listaClases(a.clases_obligatorias)), escaparHtml(listaClases(b.clases_obligatorias)));
    filaComparacion(cuerpo, "alfabeto <var>q</var>", String(a.tamano_alfabeto), String(b.tamano_alfabeto));
    filaComparacion(cuerpo, "total <var>q</var><sup><var>n</var></sup>", aproximado(a.total_sin_restricciones),
        aproximado(b.total_sin_restricciones),
        razonDesdeLogaritmos(a.log10_total_sin_restricciones, b.log10_total_sin_restricciones));
    filaComparacion(cuerpo, "válidas <var>N</var>", aproximado(a.total_contrasenas), aproximado(b.total_contrasenas),
        razonDesdeLogaritmos(a.log10_total, b.log10_total));
    filaComparacion(cuerpo, "fracción válida", porcentaje(a.fraccion_validas), porcentaje(b.fraccion_validas));
    filaComparacion(cuerpo, "entropía <var>H</var>", textoBits(a.entropia_bits), textoBits(b.entropia_bits),
        diferenciaBits(a.entropia_bits, b.entropia_bits));
    filaComparacion(cuerpo, "clasificación", escaparHtml((a.clasificacion_educativa || "no definida").toLowerCase()),
        escaparHtml((b.clasificacion_educativa || "no definida").toLowerCase()));
    filaComparacion(cuerpo, "velocidad <var>r</var>", potenciaDeDiez(a.velocidad_intentos_segundo) + " /s",
        potenciaDeDiez(b.velocidad_intentos_segundo) + " /s");
    filaComparacion(cuerpo, "tiempo esperado", legible(a.tiempo_esperado_legible), legible(b.tiempo_esperado_legible),
        razonDesdeLogaritmos(a.log10_tiempo_esperado_segundos, b.log10_tiempo_esperado_segundos));
    filaComparacion(cuerpo, "tiempo máximo", legible(a.tiempo_maximo_legible), legible(b.tiempo_maximo_legible),
        razonDesdeLogaritmos(a.log10_tiempo_maximo_segundos, b.log10_tiempo_maximo_segundos));
    tabla.appendChild(cuerpo);

    // Entropía: barras de bloques con escala lineal hasta 128 bits
    const grafica = elemento("grafica-entropia");
    grafica.innerHTML = "";
    filaBarra(grafica, "a", a.entropia_bits === null ? 0 : Math.min(a.entropia_bits / 128, 1), textoBits(a.entropia_bits), false);
    filaBarra(grafica, "b", b.entropia_bits === null ? 0 : Math.min(b.entropia_bits / 128, 1), textoBits(b.entropia_bits), true);

    // Espacio de búsqueda en escala logarítmica (el backend envía log10 N)
    const espacio = elemento("grafica-espacio");
    espacio.innerHTML = "";
    let mayor = Math.max(a.log10_total_sin_restricciones, b.log10_total_sin_restricciones);
    if (mayor <= 0) {
        mayor = 1;
    }
    const logA = a.log10_total === null ? 0 : a.log10_total;
    const logB = b.log10_total === null ? 0 : b.log10_total;
    filaBarra(espacio, "a", logA / mayor, aproximado(a.total_contrasenas), false);
    filaBarra(espacio, "b", logB / mayor, aproximado(b.total_contrasenas), false);

    dibujarEscalaTiempo(a, b);
    elemento("tarjeta-comparacion").hidden = false;
    await dibujarCurva(datos);
}

// Escala logarítmica: la posición de cada punto es proporcional a log10(T).
function dibujarEscalaTiempo(a, b) {
    const contenedor = elemento("grafica-tiempo");
    contenedor.innerHTML = "";
    const logA = a.log10_tiempo_esperado_segundos;
    const logB = b.log10_tiempo_esperado_segundos;
    const valores = [0, 17.7];
    if (logA !== null) {
        valores.push(logA);
    }
    if (logB !== null) {
        valores.push(logB);
    }
    const minimo = Math.floor(Math.min.apply(null, valores)) - 1;
    const maximo = Math.ceil(Math.max.apply(null, valores)) + 1;
    const rango = maximo - minimo;
    const paso = Math.ceil(rango / 8);

    function posicion(valor) {
        return ((valor - minimo) / rango) * 100;
    }

    contenedor.appendChild(crear("div", "eje"));
    for (let exponente = minimo; exponente <= maximo; exponente += paso) {
        const marca = crear("div", "marca");
        marca.style.left = posicion(exponente) + "%";
        contenedor.appendChild(marca);
        const texto = crearHtml("div", "marca-texto", "10<sup>" + exponente + "</sup>");
        texto.style.left = posicion(exponente) + "%";
        contenedor.appendChild(texto);
    }
    // Referencias humanas en dos filas alternas para que no se encimen.
    for (let i = 0; i < referenciasTiempo.length; i++) {
        const referencia = referenciasTiempo[i];
        const lugar = posicion(referencia.log10_segundos);
        let clase = "referencia" + (i % 2 === 1 ? " abajo" : "");
        if (lugar > 80) {
            clase += " derecha";
        }
        const nodo = crear("div", clase, referencia.etiqueta.toLowerCase());
        nodo.style.left = lugar + "%";
        contenedor.appendChild(nodo);
    }

    const puntos = [["a", logA, a.tiempo_esperado_legible, 4], ["b", logB, b.tiempo_esperado_legible, 46]];
    for (const punto of puntos) {
        if (punto[1] === null) {
            continue;
        }
        const lugar = posicion(punto[1]);
        const nodo = crear("div", "punto-log serie-" + punto[0] + (lugar > 60 ? " derecha" : ""));
        nodo.style.top = punto[3] + "px";
        nodo.style.left = "0%";
        nodo.appendChild(crearHtml("div", "", punto[0] + " ≈ " + legible(punto[2])));
        nodo.appendChild(crear("div", "bola"));
        contenedor.appendChild(nodo);
        setTimeout(function () {
            nodo.style.left = lugar + "%";
        }, 30);
    }
}

// Curva de entropía H(n) dibujada con SVG (solo escala los puntos recibidos).
// Los colores salen de las clases CSS, así cambian solos con el tema.
async function dibujarCurva(datos) {
    const contenedor = elemento("grafica-curva");
    const pedido = {
        escenario_a: datos.escenario_a,
        escenario_b: datos.escenario_b,
        desde: 1,
        hasta: parseInt(elemento("curva-hasta").value, 10) || 32,
    };
    const resultado = await enviar("/api/curva-entropia", "POST", pedido);
    if (!resultado.ok) {
        contenedor.textContent = resultado.cuerpo.detalle;
        return;
    }
    const serieA = resultado.cuerpo.escenario_a;
    const serieB = resultado.cuerpo.escenario_b;

    const ancho = 820;
    const alto = 320;
    const margen = { izquierda: 50, derecha: 20, arriba: 15, abajo: 40 };
    let maximoY = 128;
    for (const punto of serieA.concat(serieB)) {
        if (punto.entropia_bits !== null && punto.entropia_bits > maximoY) {
            maximoY = punto.entropia_bits;
        }
    }
    maximoY = Math.ceil(maximoY / 20) * 20;
    const primero = serieA[0].longitud;
    const ultimo = serieA[serieA.length - 1].longitud;

    function x(longitud) {
        return margen.izquierda + ((longitud - primero) / Math.max(1, ultimo - primero)) * (ancho - margen.izquierda - margen.derecha);
    }
    function y(bits) {
        return alto - margen.abajo - (bits / maximoY) * (alto - margen.arriba - margen.abajo);
    }

    let svg = '<svg viewBox="0 0 ' + ancho + " " + alto + '" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Entropía en bits según la longitud n para los escenarios a y b">';
    // Umbrales de la clasificación: línea discontinua y etiqueta a la izquierda
    const umbrales = [[40, "débil"], [60, "aceptable"], [80, "fuerte"], [100, "muy fuerte"]];
    for (const umbral of umbrales) {
        if (umbral[0] > maximoY) {
            continue;
        }
        svg += '<line class="svg-umbral" x1="' + margen.izquierda + '" x2="' + (ancho - margen.derecha) + '" y1="' + y(umbral[0]) + '" y2="' + y(umbral[0]) + '"/>';
        svg += '<text class="svg-umbral-texto" x="' + (margen.izquierda + 6) + '" y="' + (y(umbral[0]) - 5) + '">'
            + umbral[0] + " bits · " + umbral[1] + "</text>";
    }
    // Ejes
    svg += '<line class="svg-eje" x1="' + margen.izquierda + '" x2="' + margen.izquierda + '" y1="' + margen.arriba + '" y2="' + (alto - margen.abajo) + '"/>';
    svg += '<line class="svg-eje" x1="' + margen.izquierda + '" x2="' + (ancho - margen.derecha) + '" y1="' + (alto - margen.abajo) + '" y2="' + (alto - margen.abajo) + '"/>';
    for (let bits = 0; bits <= maximoY; bits += 20) {
        svg += '<text class="svg-texto" x="' + (margen.izquierda - 8) + '" y="' + (y(bits) + 4) + '" text-anchor="end">' + bits + "</text>";
    }
    const pasoX = Math.ceil((ultimo - primero) / 16) || 1;
    for (let n = primero; n <= ultimo; n += pasoX) {
        svg += '<text class="svg-texto" x="' + x(n) + '" y="' + (alto - margen.abajo + 18) + '" text-anchor="middle">' + n + "</text>";
    }
    svg += '<text class="svg-texto" x="' + (ancho / 2) + '" y="' + (alto - 4) + '" text-anchor="middle">longitud n</text>';
    svg += '<text class="svg-texto" x="14" y="' + (alto / 2) + '" text-anchor="middle" transform="rotate(-90 14 ' + (alto / 2) + ')">H (bits)</text>';

    svg += lineaSerie(serieA, "serie-a", x, y);
    svg += lineaSerie(serieB, "serie-b", x, y);
    svg += "</svg>";

    contenedor.innerHTML = svg;
    const leyenda = crear("ul", "leyenda");
    for (const serie of ["a", "b"]) {
        const item = crear("li");
        item.appendChild(crear("span", "muestra serie-" + serie));
        item.appendChild(document.createTextNode("escenario " + serie));
        leyenda.appendChild(item);
    }
    contenedor.appendChild(leyenda);
}

function lineaSerie(serie, clase, x, y) {
    let puntos = "";
    let circulos = "";
    for (const punto of serie) {
        if (punto.entropia_bits === null) {
            continue;          // N = 0: entropía no definida
        }
        puntos += x(punto.longitud) + "," + y(punto.entropia_bits) + " ";
        circulos += '<circle class="svg-punto ' + clase + '" cx="' + x(punto.longitud) + '" cy="' + y(punto.entropia_bits) + '" r="3">'
            + "<title>n = " + punto.longitud + " · H = " + decimal(punto.entropia_bits) + " bits</title></circle>";
    }
    return '<polyline class="svg-serie ' + clase + '" points="' + puntos + '"/>' + circulos;
}


// ---------------------------------------------------------------------------
// [5] Sesgo modular (Unidad 5)
// ---------------------------------------------------------------------------

function crearRejilla(cantidad, claseDe, textoDe, claseExtra, idPrefijo) {
    const rejilla = crear("div", "rejilla" + (claseExtra ? " " + claseExtra : ""));
    for (let i = 0; i < cantidad; i++) {
        const celda = crear("span", claseDe(i));
        celda.title = textoDe(i);
        if (idPrefijo) {
            celda.id = idPrefijo + i;
        }
        rejilla.appendChild(celda);
    }
    return rejilla;
}

function crearLeyenda(elementos) {
    const leyenda = crear("ul", "leyenda");
    for (const item of elementos) {
        const fila = crear("li");
        fila.appendChild(crear("span", "muestra " + item[0]));
        fila.appendChild(crearHtml("span", "", item[1]));
        leyenda.appendChild(fila);
    }
    return leyenda;
}

// Dibuja los 256 bytes (aceptado / rechazado) en la rejilla de la simulación.
function prepararTira(limite) {
    const tira = elemento("tira-bytes");
    tira.innerHTML = "";
    for (let i = 0; i < 256; i++) {
        const celda = crear("span", i < limite ? "" : "rechazado");
        celda.id = "tira-" + i;
        celda.title = "byte " + i + " · " + (i < limite ? "aceptado" : "rechazado");
        tira.appendChild(celda);
    }
    tira.setAttribute("aria-label", "256 valores de un byte: " + limite + " aceptados (0 a " + (limite - 1)
        + ") y " + (256 - limite) + " rechazados (" + limite + " a 255)");
    const nueva = crearLeyenda([["", "aceptado (<var>b</var> &lt; " + limite + ")"],
        ["rechazado", "rechazado (<var>b</var> ≥ " + limite + ")"]]);
    elemento("leyenda-tira").innerHTML = nueva.innerHTML;
}

async function analizarSesgo() {
    const tamano = elemento("tamano-sesgo").value;
    const contenedor = elemento("resultados-sesgo");
    contenedor.innerHTML = "";
    for (const boton of document.querySelectorAll("[data-tamano]")) {
        boton.setAttribute("aria-pressed", boton.dataset.tamano === String(tamano) ? "true" : "false");
    }
    const resultado = await enviar("/api/sesgo-modular?tamano=" + encodeURIComponent(tamano), "GET");
    if (!resultado.ok) {
        mostrarMensaje("mensaje-sesgo", resultado.cuerpo.detalle, "error");
        return;
    }
    mostrarMensaje("mensaje-sesgo", "", "");
    const s = resultado.cuerpo;

    contenedor.appendChild(crearHtml("pre", "formula",
        "<var>m</var> = <var>c</var>·<var>t</var> + <var>r</var>   →   <span class=\"cifra-acento\">"
        + s.m + " = " + s.cociente + " × " + s.tamano_alfabeto + " + " + s.residuo + "</span>"));

    const datos = crear("div");
    datos.appendChild(crearKV("residuos con <var>c</var>+1 = " + (s.cociente + 1) + " preimágenes (<var>j</var> &lt; <var>r</var>)",
        String(s.residuos_con_c_mas_1)));
    datos.appendChild(crearKV("residuos con <var>c</var> = " + s.cociente + " preimágenes (<var>j</var> ≥ <var>r</var>)",
        String(s.residuos_con_c)));
    datos.appendChild(crearKV("límite de rechazo ⌊<var>m</var>/<var>t</var>⌋·<var>t</var>", String(s.limite), "cifra-acento"));
    datos.appendChild(crearKV("valores rechazados", s.valores_rechazados + " (bytes " + s.limite + " … " + (s.m - 1) + ")"));
    datos.appendChild(crearKV("aceptación", s.limite + "/" + s.m + " ≈ " + decimal(s.probabilidad_aceptacion, 4)));
    datos.appendChild(crearKV("probabilidad por carácter tras el rechazo",
        "1/" + s.tamano_alfabeto + " ≈ " + decimal(s.probabilidad_uniforme, 4)));
    contenedor.appendChild(datos);

    const columnas = crear("div", "rejilla-ab");
    const sinRechazo = crear("div");
    sinRechazo.appendChild(crearHtml("h3", "subtitulo", "preimágenes por residuo sin rechazo: con sesgo"));
    sinRechazo.appendChild(crearRejilla(s.tamano_alfabeto, function (j) {
        if (s.residuo === 0) {
            return "";
        }
        return s.preimagenes_sin_rechazo[j] > s.cociente ? "sesgo3" : "sesgo2";
    }, function (j) {
        return "residuo " + j + " · " + s.preimagenes_sin_rechazo[j] + " preimágenes";
    }, "rejilla--residuos"));
    if (s.residuo === 0) {
        sinRechazo.appendChild(crearLeyenda([["", s.cociente + " preimágenes cada uno: " + s.tamano_alfabeto + " divide a 256, no hay sesgo"]]));
    } else {
        sinRechazo.appendChild(crearLeyenda([["sesgo3", (s.cociente + 1) + " preimágenes (más probable)"],
            ["sesgo2", s.cociente + " preimágenes"]]));
    }
    columnas.appendChild(sinRechazo);

    const conRechazo = crear("div");
    conRechazo.appendChild(crearHtml("h3", "subtitulo", "preimágenes por residuo con rechazo: uniforme"));
    conRechazo.appendChild(crearRejilla(s.tamano_alfabeto, function () {
        return "";
    }, function (j) {
        return "residuo " + j + " · " + s.cociente + " preimágenes";
    }, "rejilla--residuos"));
    conRechazo.appendChild(crearLeyenda([["", s.cociente + " preimágenes cada uno"]]));
    columnas.appendChild(conRechazo);
    contenedor.appendChild(columnas);

    prepararTira(s.limite);
}

// --- Simulación en cámara lenta ---

let simulacion = null;

async function iniciarSimulacion() {
    detenerSimulacion();
    const tamano = elemento("tamano-sesgo").value;
    const cantidad = elemento("cantidad-simulacion").value;
    const url = "/api/simular-rechazo?tamano=" + encodeURIComponent(tamano) + "&cantidad=" + encodeURIComponent(cantidad);
    const resultado = await enviar(url, "GET");
    if (!resultado.ok) {
        mostrarMensaje("mensaje-sesgo", resultado.cuerpo.detalle, "error");
        return;
    }
    mostrarMensaje("mensaje-sesgo", "", "");
    simulacion = {
        datos: resultado.cuerpo,
        indice: 0,
        aceptados: 0,
        rechazados: 0,
        cadena: "",
        temporizador: null,
        pausada: false,
    };

    const limite = simulacion.datos.limite;
    prepararTira(limite);
    elemento("historial-bytes").innerHTML = "";
    elemento("linea-sim").textContent = "";
    elemento("sim-limite").textContent = "límite " + limite + " (t = " + simulacion.datos.tamano_alfabeto + ")";
    elemento("sim-aceptados").textContent = "0";
    elemento("sim-rechazados").textContent = "0";
    elemento("sim-cadena").textContent = "—";

    elemento("boton-pausa").disabled = false;
    elemento("boton-pausa").textContent = "[ pausar ]";
    elemento("boton-paso").disabled = false;
    programarSiguientePaso();
}

function retardoSimulacion() {
    // El control deslizante va de lento (izquierda) a rápido (derecha).
    return 1580 - parseInt(elemento("velocidad-simulacion").value, 10);
}

function mostrarVelocidad() {
    elemento("texto-velocidad").textContent = "≈ " + decimal(1000 / retardoSimulacion(), 1) + " bytes/s";
}

function programarSiguientePaso() {
    if (simulacion === null || simulacion.pausada) {
        return;
    }
    simulacion.temporizador = setTimeout(function () {
        mostrarPaso();
        programarSiguientePaso();
    }, retardoSimulacion());
}

function detenerSimulacion() {
    if (simulacion !== null && simulacion.temporizador !== null) {
        clearTimeout(simulacion.temporizador);
    }
}

function pausarSimulacion() {
    if (simulacion === null) {
        return;
    }
    simulacion.pausada = !simulacion.pausada;
    if (simulacion.pausada) {
        detenerSimulacion();
        elemento("boton-pausa").textContent = "[ continuar ]";
    } else {
        elemento("boton-pausa").textContent = "[ pausar ]";
        programarSiguientePaso();
    }
}

function pasoManual() {
    if (simulacion === null) {
        return;
    }
    if (!simulacion.pausada) {
        pausarSimulacion();
    }
    mostrarPaso();
}

function mostrarPaso() {
    const pasos = simulacion.datos.pasos;
    if (simulacion.indice >= pasos.length) {
        detenerSimulacion();
        simulacion.pausada = true;
        elemento("boton-pausa").disabled = true;
        elemento("boton-paso").disabled = true;
        return;
    }
    const paso = pasos[simulacion.indice];
    const t = simulacion.datos.tamano_alfabeto;
    const limite = simulacion.datos.limite;

    // Resaltar el byte actual en la rejilla de 256 valores
    const anterior = document.querySelector("#tira-bytes .actual");
    if (anterior) {
        anterior.classList.remove("actual");
    }
    elemento("tira-" + paso.byte).classList.add("actual");

    elemento("sim-byte").textContent = paso.byte;
    elemento("sim-binario").textContent = "binario " + paso.byte.toString(2).padStart(8, "0");
    const cajaDecision = elemento("sim-decision-caja");
    cajaDecision.classList.remove("paso-sim--si", "paso-sim--no");

    let linea = "byte " + paso.byte + " → ¿" + paso.byte + " < " + limite + "? ";
    const registro = crear("li", paso.aceptado ? "si" : "no");
    if (paso.aceptado) {
        simulacion.aceptados++;
        const caracter = paso.caracter === null ? "#" + paso.residuo : paso.caracter;
        simulacion.cadena += caracter;
        cajaDecision.classList.add("paso-sim--si");
        elemento("sim-decision").textContent = "✓ sí";
        elemento("sim-residuo").textContent = paso.residuo;
        elemento("sim-division").textContent = paso.byte + " = " + paso.cociente + " × " + t + " + " + paso.residuo;
        elemento("sim-caracter").textContent = caracter;
        linea += "sí → " + paso.byte + " mod " + t + " = " + paso.residuo + " → '" + caracter + "'";
    } else {
        simulacion.rechazados++;
        cajaDecision.classList.add("paso-sim--no");
        elemento("sim-decision").textContent = "✕ no";
        elemento("sim-residuo").textContent = "—";
        elemento("sim-division").textContent = "se descarta: daría sesgo";
        elemento("sim-caracter").textContent = "—";
        linea += "no → se descarta";
    }
    elemento("linea-sim").textContent = linea;
    registro.textContent = linea;
    const lista = elemento("historial-bytes");
    lista.insertBefore(registro, lista.firstChild);
    elemento("sim-aceptados").textContent = simulacion.aceptados;
    elemento("sim-rechazados").textContent = simulacion.rechazados;
    elemento("sim-cadena").textContent = simulacion.cadena || "—";
    simulacion.indice++;
}

// --- Distribución de residuos ---

function dibujarHistograma(conteos, claseDe, maximo, esperado) {
    const caja = crear("div", "histograma");
    caja.setAttribute("role", "img");
    caja.setAttribute("aria-label", "Histograma de " + conteos.length + " residuos; valor esperado ≈ " + Math.round(esperado));
    for (let j = 0; j < conteos.length; j++) {
        const columna = crear("div", "columna " + claseDe(j));
        columna.style.height = "0%";
        columna.title = "residuo " + j + ": " + conteos[j];
        caja.appendChild(columna);
        const altura = (conteos[j] / maximo) * 100;
        setTimeout(function () {
            columna.style.height = altura + "%";
        }, 30);
    }
    const linea = crear("div", "histograma__esperado");
    linea.style.bottom = (esperado / maximo) * 100 + "%";
    linea.appendChild(crear("span", "", "esperado ≈ " + agruparEntero(String(Math.round(esperado)))));
    caja.appendChild(linea);
    return caja;
}

function textoChi(valor, critico) {
    const linea = crear("p", "chi");
    linea.appendChild(document.createTextNode("χ² = " + decimal(valor) + " · crítico al 1 % ≈ " + decimal(critico) + " → "));
    if (valor > critico) {
        linea.appendChild(crear("span", "rechaza", "se rechaza la uniformidad"));
    } else {
        linea.appendChild(crear("span", "acepta", "no se rechaza la uniformidad"));
    }
    return linea;
}

async function simularDistribucion() {
    const tamano = elemento("tamano-sesgo").value;
    const muestras = elemento("muestras-distribucion").value;
    const contenedor = elemento("resultados-distribucion");
    mostrarMensaje("mensaje-distribucion", "simulando…", "");
    const url = "/api/distribucion-residuos?tamano=" + encodeURIComponent(tamano) + "&cantidad=" + encodeURIComponent(muestras);
    const resultado = await enviar(url, "GET");
    contenedor.innerHTML = "";
    if (!resultado.ok) {
        mostrarMensaje("mensaje-distribucion", resultado.cuerpo.detalle, "error");
        return;
    }
    const d = resultado.cuerpo;
    mostrarMensaje("mensaje-distribucion", agruparEntero(String(d.muestras)) + " bytes de secrets · t = " + d.tamano_alfabeto
        + " · grados de libertad = " + d.grados_libertad, "");

    let maximo = 1;
    for (const valor of d.conteo_sin_rechazo.concat(d.conteo_con_rechazo)) {
        if (valor > maximo) {
            maximo = valor;
        }
    }
    const menorPreimagen = Math.min.apply(null, d.preimagenes_teoricas);
    // Valor esperado por residuo si la distribución fuera uniforme.
    const esperadoAntes = d.muestras / d.tamano_alfabeto;
    const esperadoDespues = d.aceptados / d.tamano_alfabeto;

    const antes = crear("div");
    antes.appendChild(crearHtml("h3", "subtitulo", "antes: <var>b</var> mod <var>t</var> con todos los bytes"));
    antes.appendChild(dibujarHistograma(d.conteo_sin_rechazo, function (j) {
        return d.preimagenes_teoricas[j] > menorPreimagen ? "alta" : "baja";
    }, maximo, esperadoAntes));
    if (menorPreimagen !== Math.max.apply(null, d.preimagenes_teoricas)) {
        antes.appendChild(crearLeyenda([["sesgo3", "residuos con más preimágenes"], ["sesgo2", "residuos con menos"]]));
    }
    antes.appendChild(textoChi(d.chi_cuadrado_sin_rechazo, d.valor_critico_1_por_ciento));
    contenedor.appendChild(antes);

    const despues = crear("div");
    despues.appendChild(crearHtml("h3", "subtitulo", "después: solo <var>b</var> &lt; " + d.limite + " ("
        + agruparEntero(String(d.aceptados)) + " aceptados)"));
    despues.appendChild(dibujarHistograma(d.conteo_con_rechazo, function () {
        return "";
    }, maximo, esperadoDespues));
    despues.appendChild(crearLeyenda([["", "todos los residuos con la misma probabilidad"]]));
    despues.appendChild(textoChi(d.chi_cuadrado_con_rechazo, d.valor_critico_1_por_ciento));
    contenedor.appendChild(despues);
}


// ---------------------------------------------------------------------------
// [6] Historial
// ---------------------------------------------------------------------------

function clasesHistorial(texto) {
    return texto.replace(/minusculas|mayusculas|digitos|simbolos/g, nombreClase);
}

async function cargarHistorial() {
    const tabla = elemento("tabla-historial");
    const resultado = await comprobarHistorial();
    tabla.innerHTML = "";
    if (!resultado.ok) {
        elemento("aviso-historial").hidden = false;
        mostrarMensaje("mensaje-historial", "", "");
        return;
    }
    elemento("aviso-historial").hidden = true;
    const experimentos = resultado.cuerpo;
    if (experimentos.length === 0) {
        mostrarMensaje("mensaje-historial", "// aún no hay experimentos guardados. usa [ guardar en historial ] en la calculadora.", "");
        return;
    }
    mostrarMensaje("mensaje-historial", experimentos.length + " experimento(s) guardado(s).", "");

    const cabecera = document.createElement("thead");
    filaTabla(cabecera, ["id", "fecha", "<var>n</var>", "clases (* obligatoria)", "<var>q</var>", "válidas <var>N</var>",
        "<var>H</var>", "perfil", "tiempo esperado", ""], true, [0, 2, 4, 5, 6, 8]);
    tabla.appendChild(cabecera);
    const cuerpo = document.createElement("tbody");
    for (const e of experimentos) {
        const fila = filaTabla(cuerpo, [
            String(e.id),
            escaparHtml(e.fecha),
            String(e.longitud),
            escaparHtml(clasesHistorial(e.descripcion_clases || e.clases_seleccionadas.join(", "))),
            String(e.tamano_alfabeto),
            aproximado(e.total_contrasenas),
            e.entropia_bits === null ? "—" : decimal(e.entropia_bits) + " bits",
            escaparHtml(textoPerfil(e.perfil_ataque) + " · " + textoPotencia(String(e.velocidad)) + "/s"),
            e.tiempo_esperado_segundos === null ? "no definido" : duracion(e.tiempo_esperado_segundos),
            "",
        ], false, [0, 2, 4, 5, 6, 8]);
        fila.children[3].className = "clases";
        const boton = crear("button", "btn btn--texto", "[ eliminar ]");
        boton.type = "button";
        boton.setAttribute("aria-label", "Eliminar experimento " + e.id);
        boton.addEventListener("click", function () {
            eliminarExperimento(e.id);
        });
        fila.lastChild.appendChild(boton);
    }
    tabla.appendChild(cuerpo);
}

async function eliminarExperimento(id) {
    const resultado = await enviar("/api/historial/" + id, "DELETE");
    if (!resultado.ok) {
        mostrarMensaje("mensaje-historial", resultado.cuerpo.detalle, "error");
        return;
    }
    cargarHistorial();
}


// ---------------------------------------------------------------------------
// Inicio
// ---------------------------------------------------------------------------

async function cargarReferencias() {
    const resultado = await enviar("/api/referencias-tiempo", "GET");
    if (resultado.ok) {
        referenciasTiempo = resultado.cuerpo;
    }
}

async function cargarPerfiles() {
    const resultado = await enviar("/api/perfiles", "GET");
    if (resultado.ok) {
        velocidadesPerfil = resultado.cuerpo;
    }
}

async function iniciar() {
    pintarBotonTema();
    elemento("btn-tema").addEventListener("click", cambiarTema);
    await cargarPerfiles();

    const todas = ["minusculas", "mayusculas", "digitos", "simbolos"];
    crearFormulario("generador", { longitud: 12, permitidas: todas, obligatorias: todas, conVelocidad: false });
    crearFormulario("calculadora", { longitud: 12, permitidas: todas, obligatorias: todas, conVelocidad: true,
        perfil: "offline_rapido", alCambiar: calcularEnVivo });
    crearFormulario("inclusion", { longitud: 8, permitidas: todas, obligatorias: todas, conVelocidad: false });
    crearFormulario("a", { longitud: 8, permitidas: ["minusculas"], obligatorias: [], conVelocidad: true, perfil: "offline_rapido" });
    crearFormulario("b", { longitud: 12, permitidas: todas, obligatorias: todas, conVelocidad: true, perfil: "offline_rapido" });

    for (const boton of document.querySelectorAll('[role="tab"]')) {
        boton.addEventListener("click", function () {
            cambiarPestana(boton.dataset.seccion);
        });
        boton.addEventListener("keydown", moverConTeclado);
    }
    elemento("boton-generar").addEventListener("click", generar);
    elemento("boton-otra").addEventListener("click", generar);
    elemento("boton-copiar").addEventListener("click", copiarContrasena);
    elemento("ejemplo-generador").addEventListener("click", function () {
        cargarEjemplo72("generador");
        generar();
    });

    elemento("boton-calcular").addEventListener("click", calcular);
    elemento("boton-guardar").addEventListener("click", guardarExperimento);
    elemento("ejemplo-calculadora").addEventListener("click", function () {
        cargarEjemplo72("calculadora");
        calcular();
    });

    elemento("boton-inclusion").addEventListener("click", verDesglose);
    elemento("boton-reproducir").addEventListener("click", reproducirPasos);
    elemento("ejemplo-inclusion").addEventListener("click", function () {
        cargarEjemplo72("inclusion");
        verDesglose();
    });
    for (const boton of document.querySelectorAll(".filtro")) {
        boton.addEventListener("click", cambiarFiltro);
    }

    elemento("boton-comparar").addEventListener("click", comparar);
    elemento("boton-recargar").addEventListener("click", cargarHistorial);
    elemento("boton-reintentar").addEventListener("click", cargarHistorial);

    elemento("boton-sesgo").addEventListener("click", analizarSesgo);
    for (const boton of document.querySelectorAll("[data-tamano]")) {
        boton.addEventListener("click", function () {
            elemento("tamano-sesgo").value = boton.dataset.tamano;
            analizarSesgo();
        });
    }
    elemento("boton-simular").addEventListener("click", iniciarSimulacion);
    elemento("boton-pausa").addEventListener("click", pausarSimulacion);
    elemento("boton-paso").addEventListener("click", pasoManual);
    elemento("velocidad-simulacion").addEventListener("input", mostrarVelocidad);
    elemento("boton-distribucion").addEventListener("click", simularDistribucion);
    mostrarVelocidad();

    // Si el sistema cambia de tema y no se eligió uno a mano, se actualiza el botón.
    window.matchMedia("(prefers-color-scheme: light)").addEventListener("change", pintarBotonTema);

    cargarReferencias();
    await comprobarHistorial();
    calcular();
    analizarSesgo();
}

iniciar();
