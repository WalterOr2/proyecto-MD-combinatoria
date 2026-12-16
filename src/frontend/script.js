// Interfaz: lee el escenario, llama a la API y dibuja los resultados.
// N llega como texto: JavaScript pierde precisión con enteros mayores que 2^53 - 1.

const $ = (id) => document.getElementById(id);
const CLASES = [["minusculas", "a-z", 26], ["mayusculas", "A-Z", 26], ["digitos", "0-9", 10], ["simbolos", "!#$%", 32]];
const estado = { minusculas: "obligatoria", mayusculas: "obligatoria", digitos: "obligatoria", simbolos: "obligatoria" };

async function pedir(url, datos) {
    const opciones = datos ? { method: "POST", headers: { "Content-Type": "application/json" },
                               body: JSON.stringify(datos) } : {};
    const respuesta = await fetch(url, opciones);
    const json = await respuesta.json();
    if (!respuesta.ok) throw new Error(json.detalle || "Datos con formato incorrecto.");
    return json;
}

// "333061772956016262512640" -> "3,33 × 10²³" (se cuentan los dígitos, sin convertir a número)
function cientifica(texto) {
    if (texto.length <= 7) return texto;
    return texto[0] + "," + texto.slice(1, 3) + " × 10<sup>" + (texto.length - 1) + "</sup>";
}

const potencias = (texto) => texto.replace(/× 10\^(\d+)/, "× 10<sup>$1</sup>");

function llenarKV(id, filas) {
    $(id).innerHTML = filas.map(([clave, valor]) => "<div><dt>" + clave + "</dt><dd>" + valor + "</dd></div>").join("");
}

function medidor(id, h, clasificacion) {
    const ancho = h === null ? 0 : Math.min(h, 128) / 128 * 100;
    $(id).innerHTML = "entropía <i>H</i> = log₂<i>N</i> = <span class='acento'>" +
        (h === null ? "no definida" : h + " bits") + "</span> · " + (clasificacion || "N = 0") +
        "<div class='barra'><div style='width:" + ancho + "%'></div></div>0 · · · 40 · · · 80 · · · 128 bits";
}

function dibujarClases() {
    $("clases").innerHTML = CLASES.map(([nombre, simbolos, tamano]) =>
        "<div class='clase'><span>" + simbolos + " <span class='nota'>" + tamano + "</span></span><span class='opciones'>" +
        ["no", "permitida", "obligatoria"].map((op) =>
            "<button data-clase='" + nombre + "' data-op='" + op + "' class='" + (estado[nombre] === op ? "activa" : "") +
            "'>" + op + "</button>").join("") + "</span></div>").join("");
}

function leerEscenario() {
    const nombres = CLASES.map((c) => c[0]);
    return {
        longitud: Number($("longitud").value),
        clases: nombres.filter((n) => estado[n] !== "no"),
        obligatorias: nombres.filter((n) => estado[n] === "obligatoria"),
        velocidad: $("velocidad").value,
    };
}

async function calcular() {
    $("error").textContent = "";
    try {
        const r = await pedir("/api/calcular", leerEscenario());
        $("principal").classList.remove("con-error");
        $("btn-guardar").textContent = "[ guardar en historial ]";
        medidor("medidor-1", r.entropia, r.clasificacion);
        medidor("medidor-2", r.entropia, r.clasificacion);
        llenarKV("kv-generador", [["alfabeto <i>q</i>", r.q], ["válidas <i>N</i>", cientifica(r.total)],
                                  ["proporción válida <i>N/qⁿ</i>", (r.fraccion_validas * 100).toFixed(2) + " %"]]);
        $("tiempo").innerHTML = r.tiempo_esperado_texto ? potencias(r.tiempo_esperado_texto) : "no hay contraseñas";
        llenarKV("kv-calculadora", [
            ["alfabeto <i>q</i>", r.q], ["longitud <i>n</i>", r.longitud],
            ["total <i>qⁿ</i>", cientifica(r.total_sin_restricciones)],
            ["válidas <i>N</i> (inclusión-exclusión)", "<span class='acento'>" + cientifica(r.total) + "</span>"],
            ["valor exacto", r.total.length + " dígitos"],
            ["velocidad <i>r</i>", cientifica(r.velocidad) + " intentos/s"],
            ["peor caso <i>N/r</i>", r.tiempo_maximo ? potencias(r.tiempo_maximo.replace(/E\+?(-?\d+)/, " × 10^$1")) + " s" : "—"]]);
        $("expresion").innerHTML = "<i>N</i> = " + r.expresion.replace(/\^(\d+)/g, "<sup>$1</sup>") +
            " = <span class='acento'>" + cientifica(r.total) + "</span>";
        $("tabla-terminos").innerHTML = "<tr><th>J ⊆ K</th><th>signo</th><th>q − Σc<sub>j</sub></th><th class='num'>término</th></tr>" +
            r.terminos.map((t, i) => "<tr><td>#" + (i + 1) + "</td><td>" + t.signo + "</td><td>" + t.disponibles +
                "<sup>" + r.longitud + "</sup></td><td class='num'>" + cientifica(t.termino) + "</td></tr>").join("");
    } catch (e) {
        $("error").textContent = e.message;
        $("principal").classList.add("con-error");    // los resultados viejos quedan atenuados
    }
}

async function generar() {
    try {
        const r = await pedir("/api/generar", leerEscenario());
        $("contrasena").textContent = r.contrasena;
        await calcular();
        $("kv-generador").insertAdjacentHTML("beforeend", "<div><dt>cadenas probadas</dt><dd>" + r.intentos + "</dd></div>");
    } catch (e) {
        $("contrasena").textContent = "—";
        $("error").textContent = e.message;
    }
}

async function guardar() {
    try {
        await pedir("/api/historial", leerEscenario());
        $("btn-guardar").textContent = "[ guardado ✓ ]";
    } catch (e) {
        $("error").textContent = e.message;
    }
}

async function cargarHistorial() {
    try {
        const filas = await pedir("/api/historial");
        const corto = (t) => t ? t.split(",").map((n) => CLASES.find((c) => c[0] === n)[1]).join(" ") : "—";
        $("tabla-historial").innerHTML = "<tr><th>id</th><th>fecha</th><th>n</th><th>clases</th><th>obligatorias</th><th>N</th><th>H (bits)</th></tr>" +
            filas.map((f) => "<tr><td>" + [f.id, f.fecha, f.longitud, corto(f.clases), corto(f.obligatorias),
                cientifica(f.total), f.entropia ?? "no definida"].join("</td><td>") + "</td></tr>").join("");
    } catch (e) {
        $("tabla-historial").innerHTML = "<tr><td class='error'>" + e.message + "</td></tr>";
    }
}

async function analizarSesgo() {
    try {
        const s = await pedir("/api/sesgo?t=" + $("tamano").value);
        const rejilla = (fn) => "<div class='rejilla'>" + s.preimagenes.map((p, j) => "<span class='" + fn(p, j) + "'></span>").join("") + "</div>";
        const histograma = (conteos, plano) => {
            const maximo = Math.max(...conteos);
            return "<div class='histograma" + (plano ? " plano" : "") + "'>" +
                conteos.map((c) => "<span style='height:" + (c / maximo * 100) + "%'></span>").join("") + "</div>";
        };
        const decision = (x) => x > s.valor_critico ? "<span class='error'>✕ se rechaza la uniformidad</span>"
                                                    : "<span class='ok'>✓ no se rechaza la uniformidad</span>";
        $("resultado-sesgo").innerHTML =
            "<p class='hero hero--acento'>256 = " + s.c + " · " + s.t + " + " + s.r + "</p>" +
            "<dl class='kv'>" + [["residuos con c+1 = " + (s.c + 1) + " preimágenes (j &lt; r)", s.r],
                ["residuos con c = " + s.c + " preimágenes (j ≥ r)", s.t - s.r],
                ["límite de rechazo c·t", "<span class='acento'>" + s.limite + "</span>"],
                ["bytes rechazados", 256 - s.limite + (s.r ? " (de " + s.limite + " a 255)" : "")],
                ["aceptación", s.limite + "/256 = " + (s.limite / 256).toFixed(4)]]
                .map(([k, v]) => "<div><dt>" + k + "</dt><dd>" + v + "</dd></div>").join("") + "</dl>" +
            "<div class='dos'><div><h2>### preimágenes sin rechazo</h2>" + rejilla((p) => p > s.c ? "mas" : "") +
            "<p class='nota'>■ ámbar: " + (s.c + 1) + " preimágenes (más probables)</p></div>" +
            "<div><h2>### con rechazo: uniforme</h2>" + rejilla(() => "igual") +
            "<p class='nota'>■ verde: " + s.c + " preimágenes cada uno</p></div>" +
            "<div><h2>### antes: b mod t con todos los bytes</h2>" + histograma(s.conteo_sin_rechazo, false) +
            "<p>χ² = " + s.chi_sin_rechazo + " · crítico 1 % = " + s.valor_critico + " → " + decision(s.chi_sin_rechazo) + "</p></div>" +
            "<div><h2>### después: solo b &lt; " + s.limite + "</h2>" + histograma(s.conteo_con_rechazo, true) +
            "<p>χ² = " + s.chi_con_rechazo + " · crítico 1 % = " + s.valor_critico + " → " + decision(s.chi_con_rechazo) + "</p></div></div>";
    } catch (e) {
        $("resultado-sesgo").innerHTML = "<p class='error'>" + e.message + "</p>";
    }
}

function cambiarPestana(nombre) {
    document.querySelectorAll(".pestanas button").forEach((b) => b.classList.toggle("activa", b.dataset.pestana === nombre));
    ["generador", "calculadora", "inclusion", "sesgo", "historial"].forEach((id) => { $(id).hidden = id !== nombre; });
    $("principal").hidden = nombre === "sesgo" || nombre === "historial";
    if (nombre === "historial") cargarHistorial();
    if (nombre === "sesgo" && !$("resultado-sesgo").innerHTML) analizarSesgo();
}

function aplicarTema(tema) {
    document.documentElement.dataset.tema = tema;
    $("btn-tema").textContent = "[ tema: " + tema + " ]";
    localStorage.setItem("tema", tema);           // lo único que se guarda en el navegador
}

// Eventos
document.querySelector(".pestanas").onclick = (e) => e.target.dataset.pestana && cambiarPestana(e.target.dataset.pestana);
$("clases").onclick = (e) => {
    if (!e.target.dataset.op) return;
    estado[e.target.dataset.clase] = e.target.dataset.op;
    dibujarClases();
    calcular();
};
$("longitud").oninput = calcular;
$("velocidad").onchange = calcular;
$("btn-generar").onclick = generar;
$("btn-copiar").onclick = () => navigator.clipboard.writeText($("contrasena").textContent);
$("btn-guardar").onclick = guardar;
$("btn-actualizar").onclick = cargarHistorial;
$("btn-sesgo").onclick = analizarSesgo;
$("btn-tema").onclick = () => aplicarTema(document.documentElement.dataset.tema === "claro" ? "oscuro" : "claro");
$("rapidos").innerHTML = [94, 62, 26, 64].map((t) => "<button class='btn rapido'>" + t + "</button>").join(" ");
$("rapidos").onclick = (e) => { if (e.target.tagName === "BUTTON") { $("tamano").value = e.target.textContent; analizarSesgo(); } };

aplicarTema(localStorage.getItem("tema") || "oscuro");
dibujarClases();
generar();
