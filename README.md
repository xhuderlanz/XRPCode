# XRPCode · bloques estilo Pybricks (fork)

> **EN (short):** A fork of [Open-STEM/XRPCode](https://github.com/Open-STEM/XRPCode) that adds a **Pybricks-style block palette**, a small MicroPython library (`pybricks_xrp`) that gives the XRP `DriveBase`, `Motor` and `multitask` with the same names and behaviour as Pybricks, and a Python code panel. Documentation is in Spanish (`docs/`). **Experimental: tested only in simulation, not on a real XRP yet.** Licensed GPL-3.0 like the original.

Este fork de [XRPCode](https://github.com/Open-STEM/XRPCode) (el editor web del robot XRP) nació para que niños que ya usan **Pybricks** (LEGO SPIKE) puedan programar un XRP con bloques casi iguales y con **multitask**.

![El editor con bloques estilo Pybricks y el panel de Python](docs/img/editor.jpg)

## Qué agrega

- **Bloques estilo Pybricks:** `set up`, `program`, `drive base drive straight … then hold`, `motor run at … by …`, `multitask until all done`, tareas propias, esperas, sensores… Con la forma, las medidas y los colores de los de Pybricks.
- **`pybricks_xrp`**, una librería de MicroPython para el XRP con `Motor`, `DriveBase` (con y sin giroscopio), `multitask`, `run_task`, `StopWatch`… y el control de movimiento propio (trayectorias que aceleran y frenan, PID, detección de atasco).
- **Panel de Python** (botón `</>`): muestra en vivo el código que generan los bloques.
- **[Documentación](docs/index.html)** en español, con los bloques dibujados en vivo, una página por tema, calibración y solución de problemas.
- **Simulación** en el computador para probar la librería y los ejemplos sin robot.

## Estado

> **Experimental.** Todo se ha probado **solo en simulación**. No se ha probado en un XRP real: los valores por defecto del control (velocidad máxima, ganancias, sentido del giroscopio) son estimaciones y hay que calibrarlos ([guía](docs/pages/calibrar.md)). Los servos todavía no están soportados por `pybricks_xrp`.

## Inicio rápido

```bash
git clone https://github.com/<tu-usuario>/XRPCode.git
cd XRPCode
python3 -m http.server 8080 --bind 127.0.0.1
```

1. Abre <http://127.0.0.1:8080/index.html> en **Chrome o Edge**.
2. Conecta el XRP (**CONNECT XRP**) y sube [`pybricks_xrp/pybricks_xrp.py`](pybricks_xrp/pybricks_xrp.py) a la carpeta `/lib` del robot con **File ▸ Upload to XRP**.
3. Crea un archivo Blockly y arma `set up` + `program`. Sigue [Tu primer programa](docs/pages/primer-programa.md).

La documentación completa se lee en <http://127.0.0.1:8080/docs/index.html>. (También funciona publicada con GitHub Pages: son archivos estáticos.)

## Estructura

| Carpeta o archivo | Qué es |
|---|---|
| `index.html`, `js/`, `css/`, … | El editor XRPCode (con los cambios de este fork) |
| [`js/pybricks_look.js`](js/pybricks_look.js) | **Nuevo.** Aspecto estilo Pybricks: renderer, colores, íconos, zoom y panel de Python |
| [`js/pybricks_blocks.js`](js/pybricks_blocks.js) | **Nuevo.** Los bloques, el Python que generan y la paleta |
| [`pybricks_xrp/`](pybricks_xrp/) | **Nuevo.** La librería para el robot, los ejemplos y las pruebas en simulación |
| [`docs/`](docs/) | **Nuevo.** Documentación en español |

## Pruebas

Solo hace falta Python 3 (sin instalar nada):

```bash
cd pybricks_xrp/simulacion
python3 test_pybricks_xrp.py       # motores, base, gyro, multitask, botón de parada
python3 test_programa_bloques.py   # el Python generado por los bloques
python3 test_ejemplos_docs.py      # cada ejemplo de la documentación
```

Qué simula y qué **no** demuestra: [Simulación y pruebas](docs/pages/simulacion.md).

## Cambios respecto a XRPCode original

Según la sección 5(a) de la GPL 3, estos son los cambios hechos sobre XRPCode (fecha: **3 de diciembre de 2026**, ver también [CHANGELOG-FORK.md](CHANGELOG-FORK.md)):

- **Archivos modificados:**
  - `index.html`: carga `js/pybricks_look.js` y `js/pybricks_blocks.js`.
  - `js/editor_wrapper.js`: usa el renderer y el tema de Pybricks, reemplaza los botones de zoom de Blockly (su imagen no cargaba), quita la papelera y agrega el panel de Python.
- **Archivos nuevos:** `js/pybricks_look.js`, `js/pybricks_blocks.js`, `pybricks_xrp/` y `docs/`.
- La **paleta de Pybricks reemplaza** a la paleta de bloques original del XRP en el editor. Los programas viejos hechos con los bloques originales siguen generando su Python.

## Mantener el fork al día

```bash
git remote add upstream https://github.com/Open-STEM/XRPCode.git
git fetch upstream
git merge upstream/main
```

Los conflictos más probables están en `index.html` y `js/editor_wrapper.js`, los dos archivos que este fork modifica.

## Licencia y créditos

Este fork es un trabajo derivado de XRPCode y se distribuye bajo la **GNU GPL versión 3** (ver [LICENSE](LICENSE)), igual que XRPLib, sobre la que corre `pybricks_xrp`. Detalles, incluidas las demás licencias que se usan, en [Licencias y créditos](docs/pages/creditos.md).

- **Pybricks:** este proyecto **no usa código ni imágenes de Pybricks**. Copia los nombres y el comportamiento descritos en su [documentación pública](https://docs.pybricks.com); las imágenes de sus bloques son "todos los derechos reservados" y no se copiaron (solo se midieron tamaños y colores). Los íconos son dibujos propios.
- **No afiliado:** este proyecto no está afiliado ni respaldado por Pybricks, LEGO, Open-STEM, WPI, FIRST ni WRO. Todos los nombres y marcas son de sus dueños.

---

# XRPCode (README original)

A web code editor for the XRP using Blockly and micropython

Features:
* Code editor with Python syntax highlighting
* Shell for interacting with the XRP MicroPython REPL
* Output from running programs shown in shell
* Filesystem panel for observing and modifying files on the XRP's flash filesystem
* File upload and REPL interaction through webSerial
* All work immediately saved to page in case of accidental page refresh or browser exit
* Import and export files to and from the web IDE and PC
* Easy connect and disconnect of XRP
    * Automatically connects XRP if it has connected to the page before

Only Google Chrome and Microsoft Edge are officially supported by the WebSerial JavaScript API
