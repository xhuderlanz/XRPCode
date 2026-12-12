// Parte del fork de XRPCode con bloques estilo Pybricks. Licencia: GNU GPL 3 (ver LICENSE).
// Archivo nuevo, 2026-12-03.
// Aspecto estilo Pybricks para el editor de bloques de XRPCode.
// Se carga despues de blockly.min.js y antes de los bloques.
//
// Medidas y colores tomados de las imagenes de bloques de la documentacion de Pybricks
// (docs.pybricks.com). Los iconos NO son los de Pybricks (esas imagenes son
// "all rights reserved"): son dibujos propios, simples, en el mismo lugar y tamano.

// ---------------------------------------------------------------------------
// Colores: [principal, secundario (rellenos de "pastillas"), borde]
// ---------------------------------------------------------------------------
const PYB_STYLES = {
    pyb_action:   ["#4c97ff", "#4180d9", "#3971bf"],   // hacer: motores, base, imprimir
    pyb_sensor:   ["#5cb1d6", "#4e96b6", "#4585a1"],   // medir: sensores, valores
    pyb_program:  ["#ffbf00", "#d9a200", "#bf8f00"],   // program, set up, multitask, tareas
    pyb_control:  ["#ffab19", "#d99115", "#bf8013"],   // esperar, repetir
    pyb_if:       ["#ff8c1a", "#d97716", "#bf6914"],   // si / si no
    pyb_logic:    ["#21a176", "#1c8964", "#197959"],   // comparar, y / o
    pyb_math:     ["#59c059", "#4ca34c", "#439043"],   // matematica
    pyb_list:     ["#00cc99", "#00ad82", "#009973"],   // listas
    pyb_function: ["#ff6680", "#d9576d", "#bf4d60"],   // llamar, variables
    pyb_hub:      ["#9a72a2", "#83618a", "#74567a"],   // sistema del hub
    pyb_comment:  ["#bfbfbf", "#a2a2a2", "#8f8f8f"],
};

function pybStyle(name) {
    const c = PYB_STYLES[name];
    return { colourPrimary: c[0], colourSecondary: c[1], colourTertiary: c[2] };
}

const PYB_BLOCK_STYLES = {};
for (const k in PYB_STYLES) PYB_BLOCK_STYLES[k] = pybStyle(k);
// estilos que usan los bloques de Blockly que vienen de serie
Object.assign(PYB_BLOCK_STYLES, {
    logic_blocks: pybStyle("pyb_logic"),
    loop_blocks: pybStyle("pyb_control"),
    math_blocks: pybStyle("pyb_math"),
    text_blocks: pybStyle("pyb_action"),
    list_blocks: pybStyle("pyb_list"),
    variable_blocks: pybStyle("pyb_function"),
    variable_dynamic_blocks: pybStyle("pyb_function"),
    procedure_blocks: pybStyle("pyb_function"),
    colour_blocks: pybStyle("pyb_sensor"),
    hat_blocks: pybStyle("pyb_program"),
});

// Los bloques originales del XRP usan setColour(<tono>); se pasan a colores de la misma familia.
const PYB_BLOCK_COLOUR_MAP = {
    "352": PYB_STYLES.pyb_action[0],
    "10": PYB_STYLES.pyb_action[0],
    "300": PYB_STYLES.pyb_action[0],
    "90": PYB_STYLES.pyb_sensor[0],
    "150": PYB_STYLES.pyb_hub[0],
    "190": PYB_STYLES.pyb_function[0],
    "#ff9248": PYB_STYLES.pyb_if[0],
    "200": PYB_STYLES.pyb_control[0],
    "60": PYB_STYLES.pyb_comment[0],
};

(function patchSetColour() {
    const original = Blockly.Block.prototype.setColour;
    Blockly.Block.prototype.setColour = function (colour) {
        const mapped = PYB_BLOCK_COLOUR_MAP[String(colour).toLowerCase()];
        return original.call(this, mapped !== undefined ? mapped : colour);
    };
})();

// Las "pastillas" (sombras con numero y unidad, selector de dispositivo) toman el estilo
// del bloque donde estan, como en Pybricks.
(function patchShadowStyle() {
    const originalSetParent = Blockly.BlockSvg.prototype.setParent;
    Blockly.BlockSvg.prototype.setParent = function (parent) {
        originalSetParent.call(this, parent);
        const name = parent && parent.getStyleName ? parent.getStyleName() : "";
        if (name && this.pybInheritStyle && name !== this.getStyleName()) {
            this.setStyle(name);
        }
    };
    // cuando el bloque padre recibe su estilo (al final de init), se lo pasa a sus pastillas
    const originalSetStyle = Blockly.BlockSvg.prototype.setStyle;
    Blockly.BlockSvg.prototype.setStyle = function (name) {
        originalSetStyle.call(this, name);
        for (const child of this.getChildren(false)) {
            if (child.pybInheritStyle && child.isShadow() && child.getStyleName() !== name) {
                child.setStyle(name);
            }
        }
    };
})();

// ---------------------------------------------------------------------------
// Tema
// ---------------------------------------------------------------------------
const PYBRICKS_THEME = Blockly.Theme.defineTheme("pybricks_like", {
    base: Blockly.Themes.Classic,
    blockStyles: PYB_BLOCK_STYLES,
    categoryStyles: {},
    componentStyles: {
        workspaceBackgroundColour: "#E9EEF2",
        toolboxBackgroundColour: "#FFFFFF",
        toolboxForegroundColour: "#575E75",
        flyoutBackgroundColour: "#F3F5F7",
        flyoutForegroundColour: "#575E75",
        flyoutOpacity: 1,
        scrollbarColour: "#CECDCE",
        scrollbarOpacity: 0.8,
        insertionMarkerColour: "#000000",
        insertionMarkerOpacity: 0.2,
    },
    startHats: false,
});

// ---------------------------------------------------------------------------
// Renderer: zelos (estilo Scratch) con las medidas de los bloques de Pybricks
//   muesca 30 x 6, a 9 px del borde; esquinas de 4; bloque de una linea 44 px;
//   pastillas de 32 px; brazo de los bloques en C de 22 px.
// ---------------------------------------------------------------------------
class PybConstantProvider extends Blockly.zelos.ConstantProvider {
    constructor() {
        super();
        this.NOTCH_WIDTH = 30;
        this.NOTCH_HEIGHT = 6;
        this.NOTCH_OFFSET_LEFT = 9;
        this.CORNER_RADIUS = 4;
        this.MIN_BLOCK_HEIGHT = 44;
        this.EMPTY_STATEMENT_INPUT_HEIGHT = 40;   // hueco vacio de 40 px, como en Pybricks
        this.STATEMENT_INPUT_NOTCH_OFFSET = this.NOTCH_OFFSET_LEFT;
        this.STATEMENT_INPUT_PADDING_LEFT = 22;   // brazo izquierdo de los bloques en C
    }

    setFontConstants_(theme) {
        super.setFontConstants_(theme);
        // campos de 29.2 px de alto (numero en blanco, menus dentro del bloque)
        this.FIELD_TEXT_HEIGHT = 16.2;
        this.FIELD_BORDER_RECT_HEIGHT = 29.2;
        this.FIELD_DROPDOWN_BORDER_RECT_HEIGHT = 29.2;
    }
}

class PybRenderer extends Blockly.zelos.Renderer {
    makeConstants_() {
        return new PybConstantProvider();
    }
}

Blockly.blockRendering.register("pybricks_like", PybRenderer);

// ---------------------------------------------------------------------------
// Iconos propios (blancos, 28 x 30 para instrucciones y 25 x 25 para valores)
// ---------------------------------------------------------------------------
function pybSvg(body, w, h) {
    return "data:image/svg+xml;utf8," + encodeURIComponent(
        `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">` +
        `<g fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">${body}</g></svg>`);
}

const PYB_SEPARATOR = "data:image/svg+xml;utf8," + encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" width="3" height="30" viewBox="0 0 3 30">' +
    '<line x1="1.5" y1="1" x2="1.5" y2="29" stroke="#000" stroke-opacity=".25" stroke-linecap="round"/></svg>');

const PYB_ICON_BODIES = {
    program: '<path d="M8 7 L22 15 L8 23 Z" fill="#fff"/>',
    setup: '<rect x="4" y="7" width="20" height="16" rx="3"/><circle cx="10" cy="15" r="2" fill="#fff"/><circle cx="18" cy="15" r="2" fill="#fff"/>',
    motor: '<circle cx="14" cy="15" r="9"/><path d="M14 10.5v9M9.5 15h9"/>',
    servo: '<rect x="4" y="11" width="16" height="10" rx="2"/><circle cx="16" cy="11" r="3" fill="#fff"/><path d="M16 11l8-5"/>',
    drivebase: '<circle cx="8" cy="19" r="4.5"/><circle cx="20" cy="19" r="4.5"/><path d="M8 9h12M16 6l4 3-4 3"/>',
    sensor: '<circle cx="14" cy="15" r="2.6" fill="#fff"/><path d="M9 10a7 7 0 0 0 0 10M19 10a7 7 0 0 1 0 10M6 7a11 11 0 0 0 0 16M22 7a11 11 0 0 1 0 16"/>',
    distance: '<rect x="4" y="10" width="20" height="10" rx="2"/><circle cx="10" cy="15" r="2.5"/><circle cx="18" cy="15" r="2.5"/>',
    light: '<path d="M7 22h14M14 8v6M9 11l5 5 5-5"/>',
    hub: '<rect x="5" y="6" width="18" height="18" rx="3"/><circle cx="14" cy="15" r="3"/>',
    gyro: '<circle cx="14" cy="15" r="9"/><path d="M14 15l4-6M14 15l-4 6"/>',
    speaker: '<path d="M6 12h4l5-4v14l-5-4H6z"/><path d="M19 11a5 5 0 0 1 0 8"/>',
    lamp: '<path d="M10 19a6 6 0 1 1 8 0v3h-8z"/><path d="M11 25h6"/>',
    button: '<circle cx="14" cy="15" r="8"/><circle cx="14" cy="15" r="3" fill="#fff"/>',
    wait: '<path d="M8 6h12M8 24h12M9.5 6c0 5 9 5 9 9s-9 4-9 9M18.5 6c0 5-9 5-9 9s9 4 9 9"/>',
    multitask: '<path d="M5 10h16M17 6l4 4-4 4M5 20h16M17 16l4 4-4 4"/>',
    task: '<rect x="5" y="6" width="14" height="10" rx="2"/><rect x="9" y="14" width="14" height="10" rx="2" fill="#ffbf00"/>',
    call: '<path d="M5 15h12M13 10l5 5-5 5M21 7v16"/>',
    print: '<path d="M6 9l6 6-6 6M14 21h8"/>',
    stop: '<path d="M10 9a8 8 0 1 0 8 0M14 6v8"/>',
    comment: '<path d="M11 6l-2 18M19 6l-2 18M6 12h17M5 18h17"/>',
    watch: '<circle cx="14" cy="16" r="8"/><path d="M14 16v-4M14 16l3 2M12 5h4"/>',
    configure: '<circle cx="14" cy="15" r="3.5"/><path d="M14 5v3M14 22v3M4 15h3M21 15h3M7 8l2 2M19 20l2 2M7 22l2-2M19 10l2-2"/>',
};

function pybIcon(name, value) {
    const w = value ? 25 : 28, h = value ? 25 : 30;
    const body = PYB_ICON_BODIES[name] || PYB_ICON_BODIES.program;
    // los iconos estan dibujados en 28x30; para valores se escalan
    const g = value ? `<g transform="scale(0.85) translate(1 -1)">${body}</g>` : body;
    return { src: pybSvg(g, w, h), w: w, h: h };
}

// ---------------------------------------------------------------------------
// Paleta (toolbox)
// ---------------------------------------------------------------------------
const PYB_CATEGORY_COLOUR_MAP = {
    "Individual Motors": PYB_STYLES.pyb_action[0],
    "DriveTrain": PYB_STYLES.pyb_action[0],
    "Servos": PYB_STYLES.pyb_action[0],
    "Sensors": PYB_STYLES.pyb_sensor[0],
    "Distance": PYB_STYLES.pyb_sensor[0],
    "Reflectance": PYB_STYLES.pyb_sensor[0],
    "Gyro": PYB_STYLES.pyb_sensor[0],
    "Accelerometer": PYB_STYLES.pyb_sensor[0],
    "Control Board": PYB_STYLES.pyb_hub[0],
    "Web Server": PYB_STYLES.pyb_function[0],
    "Gamepad": PYB_STYLES.pyb_if[0],
    "Logic": PYB_STYLES.pyb_logic[0],
    "Loops": PYB_STYLES.pyb_control[0],
    "Math": PYB_STYLES.pyb_math[0],
    "Text": PYB_STYLES.pyb_action[0],
    "Lists": PYB_STYLES.pyb_list[0],
    "Variables": PYB_STYLES.pyb_function[0],
    "Functions": PYB_STYLES.pyb_function[0],
};

function pybRecolorToolbox(node) {
    if (!node) return node;
    if (node.kind && String(node.kind).toUpperCase() === "CATEGORY" && PYB_CATEGORY_COLOUR_MAP[node.name]) {
        node.colour = PYB_CATEGORY_COLOUR_MAP[node.name];
    }
    (node.contents || []).forEach(pybRecolorToolbox);
    return node;
}

// Textos de los bloques de serie, como en Pybricks
Blockly.Msg.CONTROLS_REPEAT_INPUT_DO = "";
Blockly.Msg.CONTROLS_WHILEUNTIL_INPUT_DO = "";
Blockly.Msg.CONTROLS_FOR_INPUT_DO = "";
Blockly.Msg.CONTROLS_FOREACH_INPUT_DO = "";
Blockly.Msg.CONTROLS_IF_MSG_THEN = "";

// ---------------------------------------------------------------------------
// Botones de zoom propios. Los de Blockly usan una imagen (sprites.png) que XRPCode no
// incluye y que se intenta bajar de internet, por eso salian como cuadros vacios.
// ---------------------------------------------------------------------------
function pybAddZoomControls(ws) {
    const div = ws.getInjectionDiv();
    if (!div || div.querySelector(".pyb-zoom")) return;
    const style = document.createElement("style");
    style.textContent =
        ".pyb-zoom{position:absolute;right:16px;bottom:16px;display:flex;flex-direction:column;gap:8px;z-index:20}" +
        ".pyb-zoom button{width:36px;height:36px;border:0;border-radius:50%;background:#fff;color:#575E75;" +
        "box-shadow:0 1px 4px rgba(0,0,0,.3);cursor:pointer;padding:0;display:flex;align-items:center;justify-content:center}" +
        ".pyb-zoom button:hover{background:#E9EEF2}.pyb-zoom svg{width:20px;height:20px;stroke:#575E75;fill:none;" +
        "stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}";
    document.head.appendChild(style);
    const icons = {
        "Zoom in": '<path d="M10 4v12M4 10h12"/>',
        "Zoom out": '<path d="M4 10h12"/>',
        "Center": '<circle cx="10" cy="10" r="3"/><path d="M10 2v3M10 15v3M2 10h3M15 10h3"/>',
    };
    const box = document.createElement("div");
    box.className = "pyb-zoom";
    const actions = {
        "Zoom in": () => ws.zoomCenter(1),
        "Zoom out": () => ws.zoomCenter(-1),
        "Center": () => { ws.setScale(1); ws.scrollCenter(); },
    };
    for (const name in icons) {
        const b = document.createElement("button");
        b.type = "button";
        b.title = name;
        b.setAttribute("aria-label", name);
        b.innerHTML = '<svg viewBox="0 0 20 20">' + icons[name] + "</svg>";
        b.addEventListener("click", actions[name]);
        box.appendChild(b);
    }
    div.appendChild(box);
}

// ---------------------------------------------------------------------------
// Panel desplegable con el codigo Python (como el boton </> de Pybricks).
// Se actualiza solo cada vez que cambian los bloques. Es de solo lectura.
// ---------------------------------------------------------------------------
const PYB_PY_KEYWORDS = ["from", "import", "async", "def", "await", "for", "in", "range", "while", "if", "elif",
    "else", "return", "global", "not", "and", "or", "True", "False", "None", "pass", "break", "continue", "raise"];

function pybHighlightPython(code) {
    const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const kw = new RegExp("\\b(" + PYB_PY_KEYWORDS.join("|") + ")\\b", "g");
    return code.split("\n").map(line => {
        // separar comentario y cadenas antes de colorear
        const parts = [];
        let rest = line;
        const re = /('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|#.*$)/;
        let m;
        while ((m = re.exec(rest))) {
            parts.push(["code", rest.slice(0, m.index)]);
            parts.push([m[0][0] === "#" ? "comment" : "string", m[0]]);
            rest = rest.slice(m.index + m[0].length);
        }
        parts.push(["code", rest]);
        return parts.map(([t, s]) => {
            if (t === "comment") return '<span class="pc">' + esc(s) + "</span>";
            if (t === "string") return '<span class="ps">' + esc(s) + "</span>";
            return esc(s).replace(kw, '<span class="pk">$1</span>')
                .replace(/\b(\d+(?:\.\d+)?)\b/g, '<span class="pn">$1</span>');
        }).join("");
    }).join("\n");
}

function pybAddCodePanel(ws) {
    const div = ws.getInjectionDiv();
    if (!div || div.querySelector(".pyb-code")) return;
    const style = document.createElement("style");
    style.textContent =
        ".pyb-code{position:absolute;top:0;right:0;bottom:0;width:42%;min-width:280px;max-width:640px;background:#fff;" +
        "border-left:1px solid #D0D7DE;box-shadow:-2px 0 8px rgba(0,0,0,.08);z-index:15;display:none;flex-direction:column}" +
        ".pyb-code.open{display:flex}" +
        ".pyb-code-head{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid #E1E4E8;" +
        "font:600 13px -apple-system,'Helvetica Neue',Helvetica,sans-serif;color:#575E75}" +
        ".pyb-code-head span{flex:1}" +
        ".pyb-code-head button{border:1px solid #D0D7DE;background:#F6F8FA;border-radius:6px;padding:3px 10px;cursor:pointer;" +
        "font:12px -apple-system,'Helvetica Neue',Helvetica,sans-serif;color:#24292F}" +
        ".pyb-code pre{margin:0;padding:12px;overflow:auto;flex:1;font:13px/1.5 Menlo,Consolas,monospace;color:#24292F;" +
        "white-space:pre;tab-size:4}" +
        ".pyb-code .pk{color:#CF222E}.pyb-code .ps{color:#0A3069}.pyb-code .pc{color:#6E7781;font-style:italic}" +
        ".pyb-code .pn{color:#0550AE}" +
        ".pyb-zoom.shift{right:calc(min(max(42%,280px),640px) + 16px)}" +
        ".pyb-zoom button.active{background:#4C97FF}.pyb-zoom button.active svg{stroke:#fff}";
    document.head.appendChild(style);

    const panel = document.createElement("div");
    panel.className = "pyb-code";
    panel.innerHTML = '<div class="pyb-code-head"><span>Python</span><button type="button" class="pyb-copy">Copiar</button>' +
        '<button type="button" class="pyb-close" aria-label="Cerrar">✕</button></div><pre></pre>';
    div.appendChild(panel);
    const pre = panel.querySelector("pre");

    let timer = null;
    function refresh() {
        if (!panel.classList.contains("open")) return;
        let code;
        try {
            code = Blockly.Python.workspaceToCode(ws);
        } catch (e) {
            code = "# No se pudo generar el codigo:\n# " + e.message;
        }
        pre.innerHTML = pybHighlightPython(code || "# Arrastra bloques para ver el codigo");
    }
    ws.addChangeListener(e => {
        if (e.isUiEvent) return;
        clearTimeout(timer);
        timer = setTimeout(refresh, 150);
    });

    const zoom = div.querySelector(".pyb-zoom");
    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.title = "Ver codigo Python";
    toggle.setAttribute("aria-label", "Ver codigo Python");
    toggle.innerHTML = '<svg viewBox="0 0 20 20"><path d="M7 5l-5 5 5 5M13 5l5 5-5 5"/></svg>';
    function setOpen(open) {
        panel.classList.toggle("open", open);
        toggle.classList.toggle("active", open);
        if (zoom) zoom.classList.toggle("shift", open);
        try { localStorage.setItem("pybCodePanel", open ? "1" : "0"); } catch (e) { /* sin almacenamiento */ }
        refresh();
    }
    toggle.addEventListener("click", () => setOpen(!panel.classList.contains("open")));
    panel.querySelector(".pyb-close").addEventListener("click", () => setOpen(false));
    panel.querySelector(".pyb-copy").addEventListener("click", async (ev) => {
        const btn = ev.currentTarget;
        try {
            await navigator.clipboard.writeText(Blockly.Python.workspaceToCode(ws));
            btn.textContent = "Copiado";
        } catch (e) {
            const r = document.createRange();
            r.selectNodeContents(pre);
            const s = window.getSelection();
            s.removeAllRanges();
            s.addRange(r);
            btn.textContent = "Seleccionado";
        }
        setTimeout(() => { btn.textContent = "Copiar"; }, 1500);
    });
    if (zoom) zoom.insertBefore(toggle, zoom.firstChild);
    let saved = null;
    try { saved = localStorage.getItem("pybCodePanel"); } catch (e) { /* sin almacenamiento */ }
    if (saved === "1") setOpen(true);
}

// Opciones que se mezclan en Blockly.inject.
const PYBRICKS_INJECT_OPTIONS = {
    renderer: "pybricks_like",
    theme: PYBRICKS_THEME,
    grid: { spacing: 40, length: 3, colour: "#C9CED6", snap: false },
};
