// Interfaz web. Aquí NO hay fórmulas: todos los cálculos los hace el backend
// (src/nucleo.py) y esta página solo envía parámetros y muestra resultados.

// Clases disponibles (solo para dibujar el formulario; el backend valida).
const CLASES = [
    { nombre: "minusculas", etiqueta: "Minúsculas", cantidad: 26, ejemplo: "a–z" },
    { nombre: "mayusculas", etiqueta: "Mayúsculas", cantidad: 26, ejemplo: "A–Z" },
    { nombre: "digitos", etiqueta: "Dígitos", cantidad: 10, ejemplo: "0–9" },
    { nombre: "simbolos", etiqueta: "Símbolos", cantidad: 32, ejemplo: "!\"#$%…" },
];

let ultimoEscenarioCalculado = null;


// ---------------------------------------------------------------------------
// Utilidades
// ---------------------------------------------------------------------------

function elemento(id) {
    return document.getElementById(id);
}

function mostrarMensaje(id, texto, tipo) {
    const parrafo = elemento(id);
    parrafo.textContent = texto;
    parrafo.className = "mensaje " + (tipo || "");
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

// Aproximación de un entero GRANDE recibido como texto, sin convertirlo a Number.
// Ejemplo: "333061772956016262512640" -> "≈ 3,33 × 10^23"
function aproximarEntero(texto) {
    if (texto.length <= 6) {
        return texto;
    }
    const mantisa = texto[0] + "," + texto.substring(1, 3);
    const exponente = texto.length - 1;
    return "≈ " + mantisa + " × 10^" + exponente;
}

function claseNivel(clasificacion) {
    const niveles = {
        "Muy débil": "nivel-muy-debil",
        "Débil": "nivel-debil",
        "Aceptable": "nivel-aceptable",
        "Fuerte": "nivel-fuerte",
        "Muy fuerte": "nivel-muy-fuerte",
    };
    return niveles[clasificacion] || "";
}

// Porcentaje de la barra de entropía: escala visual hasta 128 bits.
function anchoBarra(bits) {
    let porcentaje = (bits / 128) * 100;
    if (porcentaje > 100) {
        porcentaje = 100;
    }
    return porcentaje + "%";
}


// ---------------------------------------------------------------------------
// Formulario de escenario (se reutiliza en generador, calculadora y comparador)
// ---------------------------------------------------------------------------

function crearFormulario(prefijo, longitud, permitidas, obligatorias, conVelocidad) {
    let html = '<label>Longitud (n)<input type="number" id="' + prefijo + '-longitud" min="1" max="1000" value="' + longitud + '"></label>';
    html += '<table class="tabla-clases"><tr><th>Permitir</th><th>Clase</th><th>Caracteres</th><th>Obligatoria</th></tr>';

    for (const clase of CLASES) {
        const marcadaPermitir = permitidas.includes(clase.nombre) ? "checked" : "";
        const marcadaObligatoria = obligatorias.includes(clase.nombre) ? "checked" : "";
        html += "<tr>";
        html += '<td><input type="checkbox" id="' + prefijo + "-permitir-" + clase.nombre + '" ' + marcadaPermitir + "></td>";
        html += "<td>" + clase.etiqueta + " (" + clase.cantidad + ")</td>";
        html += '<td class="ejemplo">' + clase.ejemplo + "</td>";
        html += '<td><input type="checkbox" id="' + prefijo + "-obligatoria-" + clase.nombre + '" ' + marcadaObligatoria + "></td>";
        html += "</tr>";
    }
    html += "</table>";

    if (conVelocidad) {
        html += '<div class="fila-campos">';
        html += '<label>Perfil de velocidad (hipotético)<select id="' + prefijo + '-perfil">';
        html += '<option value="personalizado">Personalizado</option>';
        html += '<option value="online_limitado">Online limitado (10 intentos/s)</option>';
        html += '<option value="offline_lento" selected>Offline lento (10⁴ intentos/s)</option>';
        html += '<option value="offline_rapido">Offline rápido (10¹¹ intentos/s)</option>';
        html += '<option value="cluster">Clúster (10¹³ intentos/s)</option>';
        html += "</select></label>";
        html += '<label>Velocidad personalizada (intentos/s)<input type="text" id="' + prefijo + '-velocidad" value="1000" disabled></label>';
        html += "</div>";
    }

    elemento("formulario-" + prefijo).innerHTML = html;

    // Si una clase no está permitida, no puede ser obligatoria.
    for (const clase of CLASES) {
        elemento(prefijo + "-permitir-" + clase.nombre).addEventListener("change", function () {
            actualizarObligatorias(prefijo);
        });
    }
    if (conVelocidad) {
        elemento(prefijo + "-perfil").addEventListener("change", function () {
            const personalizado = elemento(prefijo + "-perfil").value === "personalizado";
            elemento(prefijo + "-velocidad").disabled = !personalizado;
        });
    }
    actualizarObligatorias(prefijo);
}

function actualizarObligatorias(prefijo) {
    for (const clase of CLASES) {
        const permitida = elemento(prefijo + "-permitir-" + clase.nombre).checked;
        const casilla = elemento(prefijo + "-obligatoria-" + clase.nombre);
        casilla.disabled = !permitida;
        if (!permitida) {
            casilla.checked = false;
        }
    }
}

function leerEscenario(prefijo, conVelocidad) {
    const escenario = {
        longitud: parseInt(elemento(prefijo + "-longitud").value, 10),
        clases: [],
        obligatorias: [],
    };
    for (const clase of CLASES) {
        if (elemento(prefijo + "-permitir-" + clase.nombre).checked) {
            escenario.clases.push(clase.nombre);
        }
        if (elemento(prefijo + "-obligatoria-" + clase.nombre).checked) {
            escenario.obligatorias.push(clase.nombre);
        }
    }
    if (conVelocidad) {
        escenario.perfil = elemento(prefijo + "-perfil").value;
        escenario.velocidad = elemento(prefijo + "-velocidad").value.trim();
    }
    if (isNaN(escenario.longitud)) {
        escenario.longitud = 0;
    }
    return escenario;
}


// ---------------------------------------------------------------------------
// Pestañas
// ---------------------------------------------------------------------------

function cambiarPestana(evento) {
    const seccion = evento.target.dataset.seccion;
    for (const boton of document.querySelectorAll(".pestana")) {
        boton.classList.toggle("activa", boton.dataset.seccion === seccion);
    }
    for (const bloque of document.querySelectorAll(".seccion")) {
        bloque.classList.toggle("activa", bloque.id === "seccion-" + seccion);
    }
    if (seccion === "historial") {
        cargarHistorial();
    }
}


// ---------------------------------------------------------------------------
// Módulo 1: Generador
// ---------------------------------------------------------------------------

async function generar() {
    const escenario = leerEscenario("generador", false);
    mostrarMensaje("mensaje-generador", "Generando…", "");
    const resultado = await enviar("/api/generar", "POST", escenario);

    if (!resultado.ok) {
        elemento("contrasena-generada").textContent = "—";
        elemento("boton-copiar").disabled = true;
        mostrarMensaje("mensaje-generador", resultado.cuerpo.detalle, "error");
        return;
    }
    elemento("contrasena-generada").textContent = resultado.cuerpo.contrasena;
    elemento("boton-copiar").disabled = false;
    elemento("boton-otra").disabled = false;
    mostrarMensaje("mensaje-generador", "", "");
}

async function copiarContrasena() {
    const texto = elemento("contrasena-generada").textContent;
    try {
        await navigator.clipboard.writeText(texto);
        mostrarMensaje("mensaje-generador", "Copiada al portapapeles.", "exito");
    } catch (error) {
        mostrarMensaje("mensaje-generador", "No se pudo copiar automáticamente; selecciónela manualmente.", "error");
    }
}


// ---------------------------------------------------------------------------
// Módulo 2: Calculadora
// ---------------------------------------------------------------------------

function crearDato(etiqueta, valor, detalle, ancho) {
    const caja = document.createElement("div");
    caja.className = ancho ? "dato ancho" : "dato";

    const titulo = document.createElement("div");
    titulo.className = "etiqueta";
    titulo.textContent = etiqueta;
    caja.appendChild(titulo);

    const contenido = document.createElement("div");
    contenido.className = "valor";
    contenido.textContent = valor;
    caja.appendChild(contenido);

    if (detalle) {
        const nota = document.createElement("div");
        nota.className = "detalle";
        nota.textContent = detalle;
        caja.appendChild(nota);
    }
    return caja;
}

function mostrarResultados(r) {
    const contenedor = elemento("resultados-calculadora");
    contenedor.className = "resultados";
    contenedor.innerHTML = "";

    const datos = document.createElement("div");
    datos.className = "datos";
    datos.appendChild(crearDato("Tamaño del alfabeto (q)", r.tamano_alfabeto));
    datos.appendChild(crearDato("Longitud (n)", r.longitud));

    const sinRestricciones = crearDato("Total sin restricciones (q^n)", aproximarEntero(r.total_sin_restricciones),
        r.total_sin_restricciones.length + " dígitos", true);
    datos.appendChild(sinRestricciones);

    const validas = crearDato("Contraseñas válidas (inclusión-exclusión)", r.total_contrasenas,
        aproximarEntero(r.total_contrasenas) + " · " + r.total_contrasenas.length + " dígitos", true);
    validas.querySelector(".valor").classList.add("numero-exacto");
    datos.appendChild(validas);
    contenedor.appendChild(datos);

    if (r.entropia_bits === null) {
        const aviso = document.createElement("p");
        aviso.className = "mensaje error";
        aviso.textContent = "Configuración imposible: hay más clases obligatorias que posiciones. "
            + "No existen contraseñas válidas, por lo que la entropía y los tiempos no están definidos.";
        contenedor.appendChild(aviso);
        return;
    }

    const nivel = claseNivel(r.clasificacion_educativa);
    const entropia = crearDato("Entropía H = log₂(N)", r.entropia_bits + " bits", null, true);
    const barra = document.createElement("div");
    barra.className = "barra";
    const relleno = document.createElement("div");
    relleno.className = "barra-relleno " + nivel;
    relleno.style.width = anchoBarra(r.entropia_bits);
    barra.appendChild(relleno);
    entropia.appendChild(barra);
    const etiquetaNivel = document.createElement("div");
    etiquetaNivel.className = "etiqueta-nivel " + nivel;
    etiquetaNivel.textContent = r.clasificacion_educativa + " (clasificación educativa)";
    entropia.appendChild(etiquetaNivel);

    const masDatos = document.createElement("div");
    masDatos.className = "datos";
    masDatos.appendChild(entropia);
    masDatos.appendChild(crearDato("Velocidad (V)", r.velocidad_intentos_segundo + " intentos/s", r.perfil_ataque, true));
    masDatos.appendChild(crearDato("Tiempo máximo N / V", r.tiempo_maximo_legible, r.tiempo_maximo_segundos + " s"));
    masDatos.appendChild(crearDato("Tiempo esperado (N+1) / 2V", r.tiempo_esperado_legible, r.tiempo_esperado_segundos + " s"));
    masDatos.appendChild(crearDato("Tiempo esperado con V × 100 (margen conservador)", r.tiempo_esperado_v100_legible, null, true));
    contenedor.appendChild(masDatos);
}

async function calcular() {
    const escenario = leerEscenario("calculadora", true);
    mostrarMensaje("mensaje-calculadora", "Calculando…", "");
    mostrarMensaje("mensaje-guardar", "", "");
    const resultado = await enviar("/api/calcular", "POST", escenario);

    if (!resultado.ok) {
        mostrarMensaje("mensaje-calculadora", resultado.cuerpo.detalle, "error");
        elemento("boton-guardar").disabled = true;
        return;
    }
    mostrarMensaje("mensaje-calculadora", "", "");
    mostrarResultados(resultado.cuerpo);
    ultimoEscenarioCalculado = escenario;
    elemento("boton-guardar").disabled = false;
}

async function guardarExperimento() {
    if (ultimoEscenarioCalculado === null) {
        return;
    }
    const resultado = await enviar("/api/historial", "POST", ultimoEscenarioCalculado);
    if (resultado.ok) {
        mostrarMensaje("mensaje-guardar", "Experimento guardado con id " + resultado.cuerpo.id + ".", "exito");
    } else {
        mostrarMensaje("mensaje-guardar", resultado.cuerpo.detalle, "error");
    }
}


// ---------------------------------------------------------------------------
// Módulo 3: Comparador
// ---------------------------------------------------------------------------

function filaTabla(tabla, celdas, encabezado) {
    const fila = document.createElement("tr");
    for (let i = 0; i < celdas.length; i++) {
        const celda = document.createElement(encabezado || i === 0 ? "th" : "td");
        celda.textContent = celdas[i];
        if (!encabezado && i > 0) {
            celda.className = "mono";
        }
        fila.appendChild(celda);
    }
    tabla.appendChild(fila);
}

function textoONoDefinido(valor) {
    if (valor === null) {
        return "No definido";
    }
    return valor;
}

function barraComparacion(contenedor, nombre, r) {
    const fila = document.createElement("div");
    fila.className = "grafica-fila";

    const etiqueta = document.createElement("span");
    etiqueta.textContent = nombre;
    fila.appendChild(etiqueta);

    const fondo = document.createElement("div");
    fondo.className = "barra";
    fondo.style.height = "22px";
    const barra = document.createElement("div");
    barra.className = "grafica-barra " + claseNivel(r.clasificacion_educativa);
    barra.style.width = r.entropia_bits === null ? "0%" : anchoBarra(r.entropia_bits);
    fondo.appendChild(barra);
    fila.appendChild(fondo);

    const valor = document.createElement("span");
    valor.textContent = r.entropia_bits === null ? "—" : r.entropia_bits + " bits";
    fila.appendChild(valor);

    contenedor.appendChild(fila);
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
    tabla.className = "datos-tabla";
    tabla.innerHTML = "";
    filaTabla(tabla, ["", "Escenario A", "Escenario B"], true);
    filaTabla(tabla, ["Longitud", a.longitud, b.longitud]);
    filaTabla(tabla, ["Clases", a.clases_seleccionadas.join(", "), b.clases_seleccionadas.join(", ")]);
    filaTabla(tabla, ["Obligatorias", a.clases_obligatorias.join(", ") || "Ninguna", b.clases_obligatorias.join(", ") || "Ninguna"]);
    filaTabla(tabla, ["Tamaño del alfabeto", a.tamano_alfabeto, b.tamano_alfabeto]);
    filaTabla(tabla, ["Combinaciones válidas", aproximarEntero(a.total_contrasenas), aproximarEntero(b.total_contrasenas)]);
    filaTabla(tabla, ["Entropía (bits)", textoONoDefinido(a.entropia_bits), textoONoDefinido(b.entropia_bits)]);
    filaTabla(tabla, ["Clasificación", textoONoDefinido(a.clasificacion_educativa), textoONoDefinido(b.clasificacion_educativa)]);
    filaTabla(tabla, ["Velocidad (intentos/s)", a.velocidad_intentos_segundo, b.velocidad_intentos_segundo]);
    filaTabla(tabla, ["Tiempo esperado", textoONoDefinido(a.tiempo_esperado_legible), textoONoDefinido(b.tiempo_esperado_legible)]);
    filaTabla(tabla, ["Tiempo máximo", textoONoDefinido(a.tiempo_maximo_legible), textoONoDefinido(b.tiempo_maximo_legible)]);

    const grafica = elemento("grafica-entropia");
    grafica.innerHTML = "";
    barraComparacion(grafica, "Escenario A", a);
    barraComparacion(grafica, "Escenario B", b);
    elemento("tarjeta-comparacion").hidden = false;
}


// ---------------------------------------------------------------------------
// Módulo 4: Historial
// ---------------------------------------------------------------------------

async function cargarHistorial() {
    const tabla = elemento("tabla-historial");
    const resultado = await enviar("/api/historial", "GET");
    tabla.innerHTML = "";
    if (!resultado.ok) {
        mostrarMensaje("mensaje-historial", resultado.cuerpo.detalle, "error");
        return;
    }
    const experimentos = resultado.cuerpo;
    if (experimentos.length === 0) {
        mostrarMensaje("mensaje-historial", "Todavía no hay experimentos guardados. Use «Guardar en historial» en la calculadora.", "");
        return;
    }
    mostrarMensaje("mensaje-historial", "", "");
    tabla.className = "datos-tabla";
    filaTabla(tabla, ["Id", "Fecha", "n", "Clases", "Obligatorias", "q", "Válidas", "H (bits)", "V", "T esperado (s)", "T máximo (s)", ""], true);

    for (const e of experimentos) {
        const fila = document.createElement("tr");
        const valores = [
            e.id, e.fecha, e.longitud, e.clases_seleccionadas.join(", "),
            e.clases_obligatorias.join(", ") || "—", e.tamano_alfabeto,
            aproximarEntero(e.total_contrasenas),
            e.entropia_bits === null ? "—" : e.entropia_bits.toFixed(4),
            e.velocidad,
            e.tiempo_esperado_segundos || "—",
            e.tiempo_maximo_segundos || "—",
        ];
        for (const valor of valores) {
            const celda = document.createElement("td");
            celda.textContent = valor;
            fila.appendChild(celda);
        }
        const celdaBoton = document.createElement("td");
        const boton = document.createElement("button");
        boton.className = "boton";
        boton.textContent = "Eliminar";
        boton.addEventListener("click", function () {
            eliminarExperimento(e.id);
        });
        celdaBoton.appendChild(boton);
        fila.appendChild(celdaBoton);
        tabla.appendChild(fila);
    }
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
// Módulo 5: Sesgo modular (Unidad 5)
// ---------------------------------------------------------------------------

function crearCeldas(cantidad, claseDe) {
    const rejilla = document.createElement("div");
    rejilla.className = "celdas";
    for (let i = 0; i < cantidad; i++) {
        const celda = document.createElement("div");
        celda.className = "celda " + claseDe(i);
        celda.title = String(i);
        rejilla.appendChild(celda);
    }
    return rejilla;
}

function crearLeyenda(elementos) {
    const leyenda = document.createElement("div");
    leyenda.className = "leyenda";
    for (const item of elementos) {
        const texto = document.createElement("span");
        const muestra = document.createElement("span");
        muestra.className = "muestra celda " + item[0];
        texto.appendChild(muestra);
        texto.appendChild(document.createTextNode(item[1]));
        leyenda.appendChild(texto);
    }
    return leyenda;
}

function agregarTitulo(contenedor, texto) {
    const titulo = document.createElement("h3");
    titulo.textContent = texto;
    contenedor.appendChild(titulo);
}

async function analizarSesgo() {
    const tamano = elemento("tamano-sesgo").value;
    const contenedor = elemento("resultados-sesgo");
    contenedor.innerHTML = "";
    const resultado = await enviar("/api/sesgo-modular?tamano=" + encodeURIComponent(tamano), "GET");
    if (!resultado.ok) {
        mostrarMensaje("mensaje-sesgo", resultado.cuerpo.detalle, "error");
        return;
    }
    mostrarMensaje("mensaje-sesgo", "", "");
    const s = resultado.cuerpo;

    const formula = document.createElement("div");
    formula.className = "formula";
    formula.textContent = s.m + " = " + s.cociente + " × " + s.tamano_alfabeto + " + " + s.residuo
        + "    (cociente c = " + s.cociente + ", residuo r = " + s.residuo + ")";
    contenedor.appendChild(formula);

    const datos = document.createElement("div");
    datos.className = "datos";
    datos.appendChild(crearDato("Residuos con c+1 = " + (s.cociente + 1) + " preimágenes", s.residuos_con_c_mas_1, "j < r: salen con probabilidad " + (s.cociente + 1) + "/" + s.m));
    datos.appendChild(crearDato("Residuos con c = " + s.cociente + " preimágenes", s.residuos_con_c, "j ≥ r: salen con probabilidad " + s.cociente + "/" + s.m));
    datos.appendChild(crearDato("Límite de aceptación c·t", s.limite, "Se aceptan los bytes 0 … " + (s.limite - 1)));
    datos.appendChild(crearDato("Valores rechazados", s.valores_rechazados, "Bytes " + s.limite + " … " + (s.m - 1)));
    datos.appendChild(crearDato("Probabilidad de aceptación", s.probabilidad_aceptacion.toFixed(6), s.limite + " / " + s.m));
    datos.appendChild(crearDato("Probabilidad por carácter tras el rechazo", "1/" + s.tamano_alfabeto, s.probabilidad_uniforme.toFixed(6)));
    contenedor.appendChild(datos);

    agregarTitulo(contenedor, "Los 256 valores de un byte: aceptados y rechazados");
    contenedor.appendChild(crearCeldas(s.m, function (i) {
        return i < s.limite ? "aceptado" : "rechazado";
    }));
    contenedor.appendChild(crearLeyenda([["aceptado", "aceptado (b < " + s.limite + ")"], ["rechazado", "rechazado (b ≥ " + s.limite + ")"]]));

    agregarTitulo(contenedor, "Preimágenes por carácter SIN rechazo (b mod t): con sesgo");
    contenedor.appendChild(crearCeldas(s.tamano_alfabeto, function (j) {
        if (s.residuo === 0) {
            return "igual";
        }
        return s.preimagenes_sin_rechazo[j] > s.cociente ? "mas" : "menos";
    }));
    contenedor.appendChild(crearLeyenda([["mas", (s.cociente + 1) + " preimágenes (más probable)"], ["menos", s.cociente + " preimágenes"]]));

    agregarTitulo(contenedor, "Preimágenes por carácter CON rechazo: uniforme");
    contenedor.appendChild(crearCeldas(s.tamano_alfabeto, function () {
        return "igual";
    }));
    contenedor.appendChild(crearLeyenda([["igual", s.cociente + " preimágenes cada uno"]]));
}


// ---------------------------------------------------------------------------
// Inicio
// ---------------------------------------------------------------------------

function iniciar() {
    const todas = ["minusculas", "mayusculas", "digitos", "simbolos"];
    crearFormulario("generador", 12, todas, todas, false);
    crearFormulario("calculadora", 12, todas, todas, true);
    crearFormulario("a", 8, ["minusculas"], [], true);
    crearFormulario("b", 12, todas, todas, true);

    for (const boton of document.querySelectorAll(".pestana")) {
        boton.addEventListener("click", cambiarPestana);
    }
    elemento("boton-generar").addEventListener("click", generar);
    elemento("boton-otra").addEventListener("click", generar);
    elemento("boton-copiar").addEventListener("click", copiarContrasena);
    elemento("boton-calcular").addEventListener("click", calcular);
    elemento("boton-guardar").addEventListener("click", guardarExperimento);
    elemento("boton-comparar").addEventListener("click", comparar);
    elemento("boton-recargar").addEventListener("click", cargarHistorial);
    elemento("boton-sesgo").addEventListener("click", analizarSesgo);
}

iniciar();
