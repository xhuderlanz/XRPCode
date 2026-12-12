// Parte del fork de XRPCode con bloques estilo Pybricks. Licencia: GNU GPL 3 (ver LICENSE).
// Archivo nuevo, 2026-12-03.
// Sitio de documentacion: lee las paginas de pages/*.md, las muestra y dibuja los bloques
// con el mismo renderer que usa el editor (js/pybricks_look.js y js/pybricks_blocks.js).
//
// Sintaxis especial dentro de las paginas .md:
//   @block <tipo> [modo] [{json}]   dibuja un bloque (el json se mezcla con la definicion)
//   @example <archivo.py>           muestra un ejemplo de pybricks_xrp/examples/ (que ademas se prueba en simulacion)

(function () {
    "use strict";

    // -----------------------------------------------------------------------
    // Indice de paginas
    // -----------------------------------------------------------------------
    const SECTIONS = [
        ["Empezar", [
            ["inicio", "Bienvenida"],
            ["instalar", "Instalación"],
            ["hardware", "El robot XRP"],
            ["primer-programa", "Tu primer programa"],
        ]],
        ["Bloques", [
            ["setup", "Set up y program"],
            ["drivebase", "Base de tracción"],
            ["motors", "Motores"],
            ["sensors", "Sensores"],
            ["hub", "Hub: luz, sonido y botón"],
            ["wait-multitask", "Esperar y multitask"],
            ["flow", "Control, lógica y matemática"],
        ]],
        ["Referencia", [
            ["api", "Referencia de Python"],
            ["calibrar", "Calibrar el robot"],
            ["precision", "Por qué se desviaba el robot"],
            ["diferencias", "Diferencias con Pybricks y XRPLib"],
            ["simulacion", "Simulación y pruebas"],
            ["problemas", "Solución de problemas"],
            ["creditos", "Licencias y créditos"],
        ]],
    ];
    const PAGES = [];
    for (const [, items] of SECTIONS) for (const [id, title] of items) PAGES.push({ id, title });

    const $content = document.getElementById("content");
    const $nav = document.getElementById("nav");
    const $toc = document.getElementById("toc");
    const cache = {};

    // -----------------------------------------------------------------------
    // Utilidades
    // -----------------------------------------------------------------------
    const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    const slug = s => String(s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "")
        .replace(/<[^>]+>/g, "").replace(/&[a-z]+;/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");

    async function getText(url) {
        if (cache[url] !== undefined) return cache[url];
        const r = await fetch(url, { cache: "no-cache" });
        if (!r.ok) throw new Error(url + " → " + r.status);
        return (cache[url] = await r.text());
    }

    // -----------------------------------------------------------------------
    // Markdown
    // -----------------------------------------------------------------------
    const renderer = new marked.Renderer();
    renderer.heading = function (text, level, raw) {
        const id = slug(raw);
        const a = level >= 2 && level <= 3 ? ' <a class="anchor" href="#/' + currentPage + "/" + id + '" aria-label="Enlace">#</a>' : "";
        return "<h" + level + ' id="' + id + '">' + text + a + "</h" + level + ">\n";
    };
    renderer.code = function (code, lang) {
        const l = (lang || "").toLowerCase();
        const html = l === "python" || l === "py" ? pybHighlightPython(code) : esc(code);
        return '<pre><code class="lang-' + esc(l) + '">' + html + "</code></pre>\n";
    };
    renderer.blockquote = function (quote) {
        // ">  **Cuidado** ..." → clase segun la primera palabra
        let cls = "";
        const m = /^<p><strong>(Cuidado|Ojo|Importante|Peligro|No probado)/i.exec(quote.trim());
        if (m) cls = /Peligro|Importante/i.test(m[1]) ? "stop" : "warn";
        return '<blockquote class="' + cls + '">' + quote + "</blockquote>\n";
    };
    marked.setOptions({ renderer: renderer, mangle: false, headerIds: false, gfm: true, breaks: false });

    let currentPage = "inicio";

    async function expand(md) {
        const out = [];
        for (const line of md.split("\n")) {
            let m;
            if ((m = /^@block\s+(\S+)(?:\s+([A-Za-z_]\w*))?(?:\s+(\{.*\}))?\s*$/.exec(line))) {
                out.push('\n<div class="pyb-block" data-type="' + esc(m[1]) + '" data-mode="' + esc(m[2] || "") +
                    '" data-json="' + esc(m[3] || "") + '"></div>\n');
            } else if ((m = /^@example\s+(\S+)\s*$/.exec(line))) {
                try {
                    const src = await getText("../pybricks_xrp/examples/" + m[1]);
                    out.push("\n```python\n" + src.replace(/\s+$/, "") + "\n```\n" +
                        '\n<p class="dl"><a href="../pybricks_xrp/examples/' + esc(m[1]) + '" download>Descargar ' + esc(m[1]) + "</a></p>\n");
                } catch (e) {
                    out.push('\n<div class="pyb-block-error">No se encontró el ejemplo ' + esc(m[1]) + "</div>\n");
                }
            } else {
                out.push(line);
            }
        }
        return out.join("\n");
    }

    // -----------------------------------------------------------------------
    // Bloques (se dibujan con el renderer del editor)
    // -----------------------------------------------------------------------
    let blockWs = null;
    function blockWorkspace() {
        if (blockWs) return blockWs;
        const host = document.createElement("div");
        host.style.cssText = "position:fixed;left:-10000px;top:0;width:1000px;height:700px;visibility:hidden";
        document.body.appendChild(host);
        blockWs = Blockly.inject(host, {
            renderer: "pybricks_like", theme: PYBRICKS_THEME, readOnly: true, scrollbars: false,
            zoom: { controls: false, wheel: false }, trashcan: false,
        });
        return blockWs;
    }

    function paletteEntry(type, mode) {
        let found = null;
        (function walk(n) {
            if (found || !n) return;
            if (n.kind === "block" && n.type === type && (!mode || (n.extraState && n.extraState.mode === mode))) { found = n; return; }
            (n.contents || []).forEach(walk);
        })(window.PYBRICKS_TOOLBOX);
        return found;
    }

    function drawBlock(el) {
        const type = el.dataset.type, mode = el.dataset.mode;
        try {
            if (!Blockly.Blocks[type]) throw new Error("No existe el bloque '" + type + "'");
            const ws = blockWorkspace();
            // por defecto se dibuja como sale de la paleta del editor (con sus valores y hijos)
            const entry = paletteEntry(type, mode);
            const json = entry ? JSON.parse(JSON.stringify(entry)) : { type: type };
            delete json.kind;
            if (mode && !json.extraState) json.extraState = { mode: mode };
            if (el.dataset.json) Object.assign(json, JSON.parse(el.dataset.json));
            const b = Blockly.serialization.blocks.append(json, ws);
            b.moveTo(new Blockly.utils.Coordinate(0, 0));
            const hw = b.getHeightWidth();
            const clone = b.getSvgRoot().cloneNode(true);
            clone.removeAttribute("transform");
            const ns = "http://www.w3.org/2000/svg";
            const svg = document.createElementNS(ns, "svg");
            svg.setAttribute("width", Math.ceil(hw.width + 4));
            svg.setAttribute("height", Math.ceil(hw.height + 4));
            svg.setAttribute("class", ws.getParentSvg().getAttribute("class") || "");
            // Blockly pone .blocklySvg en position:absolute y height:100%; aqui debe ocupar su propio sitio
            svg.style.cssText = "position:static;display:block;overflow:visible;background:none;width:" +
                Math.ceil(hw.width + 4) + "px;height:" + Math.ceil(hw.height + 4) + "px";
            svg.setAttribute("role", "img");
            svg.setAttribute("aria-label", "Bloque " + type + (mode ? " (" + mode + ")" : ""));
            const g = document.createElementNS(ns, "g");
            g.setAttribute("transform", "translate(2,2)");
            g.appendChild(clone);
            svg.appendChild(g);
            b.dispose(false);
            const wrap = document.createElement("div");
            wrap.className = ws.getInjectionDiv().className;
            wrap.style.cssText = "position:static;background:none;display:inline-block;width:auto;height:auto";
            wrap.appendChild(svg);
            el.innerHTML = "";
            el.appendChild(wrap);
        } catch (e) {
            el.className = "pyb-block-error";
            el.textContent = "Bloque '" + type + (mode ? " " + mode : "") + "': " + e.message;
        }
    }

    // -----------------------------------------------------------------------
    // Pagina
    // -----------------------------------------------------------------------
    function buildNav() {
        let h = "";
        for (const [title, items] of SECTIONS) {
            h += "<h4>" + esc(title) + "</h4>";
            for (const [id, t] of items) h += '<a href="#/' + id + '" data-id="' + id + '">' + esc(t) + "</a>";
        }
        $nav.innerHTML = h;
    }

    function buildToc() {
        const hs = $content.querySelectorAll("h2, h3");
        if (!hs.length) { $toc.innerHTML = ""; return; }
        let h = "<h4>En esta página</h4>";
        hs.forEach(x => {
            const text = x.childNodes[0].textContent.trim();
            h += '<a class="' + (x.tagName === "H3" ? "sub" : "") + '" href="#/' + currentPage + "/" + x.id + '">' + esc(text) + "</a>";
        });
        $toc.innerHTML = h;
    }

    function addCopyButtons() {
        $content.querySelectorAll("pre").forEach(pre => {
            const b = document.createElement("button");
            b.className = "copy"; b.type = "button"; b.textContent = "Copiar";
            b.addEventListener("click", async () => {
                try { await navigator.clipboard.writeText(pre.innerText.replace(/\nCopiar$/, "")); b.textContent = "Copiado"; }
                catch (e) { b.textContent = "Selecciona y copia"; }
                setTimeout(() => (b.textContent = "Copiar"), 1400);
            });
            pre.appendChild(b);
        });
    }

    function pager() {
        const i = PAGES.findIndex(p => p.id === currentPage);
        let h = '<div class="pager">';
        if (i > 0) h += '<a class="prev" href="#/' + PAGES[i - 1].id + '"><small>← Anterior</small>' + esc(PAGES[i - 1].title) + "</a>";
        if (i < PAGES.length - 1) h += '<a class="next" href="#/' + PAGES[i + 1].id + '"><small>Siguiente →</small>' + esc(PAGES[i + 1].title) + "</a>";
        return h + "</div>";
    }

    let loadToken = 0;
    async function show() {
        const parts = location.hash.replace(/^#\/?/, "").split("/");
        const id = PAGES.some(p => p.id === parts[0]) ? parts[0] : "inicio";
        const anchor = parts[1] || "";
        const token = ++loadToken;
        const same = id === currentPage && $content.dataset.page === id;
        currentPage = id;
        $nav.querySelectorAll("a").forEach(a => a.classList.toggle("on", a.dataset.id === id));
        $nav.classList.remove("open");
        if (!same) {
            let md;
            try {
                md = await expand(await getText("pages/" + id + ".md"));
            } catch (e) {
                $content.innerHTML = '<div class="pyb-block-error">No se pudo cargar la página: ' + esc(e.message) +
                    "<br>Abre la documentación desde un servidor (python3 -m http.server), no con doble clic.</div>";
                return;
            }
            if (token !== loadToken) return;
            $content.innerHTML = marked.parse(md) + pager();
            $content.dataset.page = id;
            const first = $content.querySelector("h1");
            document.title = (first ? first.textContent : id) + " · Bloques Pybricks para XRP";
            $content.querySelectorAll(".pyb-block").forEach(drawBlock);
            addCopyButtons();
            buildToc();
        }
        if (anchor) {
            const t = document.getElementById(anchor);
            if (t) t.scrollIntoView();
        } else {
            window.scrollTo(0, 0);
        }
    }

    // -----------------------------------------------------------------------
    // Buscador
    // -----------------------------------------------------------------------
    let index = null;
    async function buildIndex() {
        if (index) return index;
        index = [];
        await Promise.all(PAGES.map(async p => {
            try {
                const md = await getText("pages/" + p.id + ".md");
                // dividir por encabezados para que el resultado lleve a la seccion
                let title = p.title, anchor = "", buf = [];
                const flush = () => index.push({ page: p, title, anchor, text: buf.join(" ").replace(/[`*_>#|]/g, " ").replace(/\s+/g, " ") });
                for (const line of md.split("\n")) {
                    const m = /^(#{1,3})\s+(.*)$/.exec(line);
                    if (m) { flush(); title = m[2]; anchor = m[1].length > 1 ? slug(m[2]) : ""; buf = []; } else if (!/^@/.test(line)) buf.push(line);
                }
                flush();
            } catch (e) { /* ignorar */ }
        }));
        return index;
    }

    const $q = document.getElementById("q"), $res = document.getElementById("results");
    $q.addEventListener("focus", buildIndex);
    $q.addEventListener("input", async () => {
        const q = $q.value.trim().toLowerCase();
        if (q.length < 2) { $res.hidden = true; return; }
        const idx = await buildIndex();
        const words = q.split(/\s+/);
        const hits = [];
        for (const e of idx) {
            const t = e.title.toLowerCase(), x = e.text.toLowerCase();
            let score = 0;
            for (const w of words) {
                if (t.includes(w)) score += 5;
                if (x.includes(w)) score += 1; else if (!t.includes(w)) { score = -1; break; }
            }
            if (score > 0) hits.push([score, e]);
        }
        hits.sort((a, b) => b[0] - a[0]);
        $res.innerHTML = hits.slice(0, 8).map(([, e]) => {
            const k = e.text.toLowerCase().indexOf(words[0]);
            const snip = e.text.slice(Math.max(0, k - 30), k + 90).trim();
            return '<a href="#/' + e.page.id + (e.anchor ? "/" + e.anchor : "") + '"><b>' + esc(e.title) + "</b><span>" +
                esc(e.page.title) + (snip ? " — " + esc(snip) : "") + "</span></a>";
        }).join("") || '<a><b>Sin resultados</b></a>';
        $res.hidden = false;
    });
    document.addEventListener("click", ev => { if (!ev.target.closest(".search")) $res.hidden = true; });
    $res.addEventListener("click", () => { $res.hidden = true; $q.value = ""; });
    $q.addEventListener("keydown", ev => { if (ev.key === "Escape") { $res.hidden = true; $q.blur(); } });

    document.getElementById("menu").addEventListener("click", () => $nav.classList.toggle("open"));
    window.addEventListener("hashchange", show);
    buildNav();
    show();
})();
