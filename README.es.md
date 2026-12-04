# XRPCode · bloques estilo Pybricks (fork)

[English](README.md) · **Español**

Este fork de [XRPCode](https://github.com/Open-STEM/XRPCode) (el editor web del robot XRP) nació para que niños que ya usan **Pybricks** (LEGO SPIKE) puedan programar un XRP con bloques casi iguales y con **multitask**.

![El editor con bloques estilo Pybricks y el panel de Python](docs/img/editor.png)

## Qué agrega

- **Bloques estilo Pybricks:** `set up`, `program`, `drive base drive straight … then hold`, `motor run at … by …`, `multitask until all done`, tareas propias, esperas, sensores… Con la forma, las medidas y los colores de los de Pybricks.
- **`pybricks_xrp`**, una librería de MicroPython para el XRP con `Motor`, `DriveBase` (con y sin giroscopio), `multitask`, `run_task`, `StopWatch`… y el control de movimiento propio (trayectorias que aceleran y frenan, PID, detección de atasco).
- **Panel de Python** (botón `</>`): muestra en vivo el código que generan los bloques.
- **[Documentación](docs/index.html)** en español, con los bloques dibujados en vivo, una página por tema, calibración y solución de problemas.
- **Simulación** en el computador para probar la librería y los ejemplos sin robot.

## Estado

> **Experimental.** La librería y los bloques se desarrollaron y probaron en simulación. Una primera prueba en un XRP real hizo que el robot se moviera, pero su precisión, el sentido del giroscopio y las ganancias del control **todavía no se han medido ni calibrado**. Los valores por defecto (velocidad máxima, ganancias, sentido del giroscopio) son estimaciones y hay que calibrarlos ([guía](docs/pages/calibrar.md)). Los servos todavía no están soportados por `pybricks_xrp`.

## Inicio rápido (solo el editor)

```bash
git clone https://github.com/xhuderlanz/XRPCode.git
cd XRPCode
python3 -m http.server 8080 --bind 127.0.0.1
```

Abre <http://127.0.0.1:8080/index.html> en **Chrome o Edge**. Sin robot puedes armar programas de bloques y ver el Python que generan. La documentación se lee en <http://127.0.0.1:8080/docs/index.html>. (También funciona publicada con GitHub Pages: son archivos estáticos.)

## Usarlo con un XRP real, paso a paso

Necesitas un **XRP Controller** (RP2350; se incluye el firmware de la placa antigua RP2040, pero la librería no se ha probado en ella), un cable USB de datos, baterías, y **Chrome o Edge** (el editor habla con el robot por WebSerial; Brave también funcionó en las pruebas).

### 1. Instalar MicroPython en el robot (solo si tiene otro firmware)

Si el robot tenía otro firmware (por ejemplo el de **WPILib/FRC**), el editor no lo ve: **Connect via USB** solo lista placas que se identifican como el XRP con MicroPython. Instala MicroPython a mano:

1. Conecta el robot por USB. Mantén pulsado **BOOTSEL**, pulsa y suelta **RESET**, y suelta **BOOTSEL**. Aparece una unidad llamada `RP2350` (o `RPI-RP2` en la placa antigua).
2. Arrastra a esa unidad el archivo que corresponde, de este repositorio:
   - `RP2350` → [`micropython/firmware2350.uf2`](micropython/firmware2350.uf2)
   - `RPI-RP2` → [`micropython/firmware2040.uf2`](micropython/firmware2040.uf2)
3. El robot se reinicia solo. Al instalar el firmware se borra todo lo que había guardado en el robot.

### 2. Conectar desde el editor

1. Inicia el servidor y abre el editor (ver *Inicio rápido*).
2. **Cierra todas las demás pestañas de XRPCode**, incluida la oficial `xrpcode.wpi.edu`. El puerto serie solo lo puede abrir una página a la vez; si otra pestaña lo tiene, sale *Connection FAILED*.
3. Pulsa **CONNECT XRP ▸ CONNECT VIA USB** y elige el robot.
4. Si el editor avisa de que **los archivos de XRPLib están desactualizados**, pulsa **OK** y espera a que la barra llegue a 100 % (un minuto, más o menos). No desconectes el cable.

### 3. Subir la librería (una sola vez)

Sube [`pybricks_xrp/pybricks_xrp.py`](pybricks_xrp/pybricks_xrp.py) con **File ▸ Upload to XRP** y elige la carpeta **`/lib`** (no `/lib/XRPLib`, que el editor reescribe al actualizar). Al volver a instalar el firmware se borra, así que repite este paso tras cada cambio de firmware.

Compruébalo en el panel **Shell**:

```python
import asyncio
import pybricks_xrp
```

Si no sale ningún error, está listo. `ImportError: no module named 'pybricks_xrp'` significa que el archivo no está en `/lib`.

### 4. Ejecutar un programa

1. Crea un archivo Blockly y arma `set up` + `program`.
2. **Enciende el robot:** baterías puestas y el interruptor de energía **encendido**. Solo con USB la placa funciona pero **los motores no**; el editor te avisa.
3. Pon el robot en el suelo con espacio libre por delante.
4. **File ▸ Save to XRP** (o **Cmd/Ctrl+S**) y pulsa **RUN**. El robot ahora **espera su botón de usuario** (el LED de la placa queda encendido). **Pulsa el botón para empezar** el programa, púlsalo otra vez para **detenerlo** y una vez más para **ejecutarlo de nuevo** desde el principio. **STOP** en el editor también lo detiene. Para que corra una sola vez al pulsar RUN, agrega en `set up` el bloque `run program` y elige *once, when RUN is pressed*.

### 5. Calibrar

Sigue la [guía de calibración](docs/pages/calibrar.md): sentido del giroscopio, diámetro de la rueda y separación entre ruedas, velocidad máxima de los motores y ganancias del control.

### Si algo falla

| Síntoma | Causa y solución |
|---|---|
| **Connect via USB** no hace nada o la lista está vacía | El robot no tiene MicroPython (paso 1), o el navegador no tiene WebSerial. |
| *Connection FAILED. Check cable and try again* | Otra pestaña o programa tiene el puerto abierto. Cierra las demás pestañas de XRPCode, o cierra y vuelve a abrir el navegador. |
| "Update in Progress" no termina | Estás usando el XRPCode original abierto como `/index.html`. Este fork lo corrige; recarga con Cmd/Ctrl+Shift+R. |
| `UnicodeError` al pulsar RUN | El programa lo guardó el editor original, que escribía los caracteres no ASCII (`°`) como bytes inválidos. Este fork lo corrige; recarga, **Save to XRP** otra vez y pulsa RUN. |
| `ImportError: no module named 'pybricks_xrp'` | Sube la librería a `/lib` (paso 3). |
| Pulsas RUN y no pasa nada | Es lo esperado: el programa espera el botón del robot (paso 4). |
| El programa corre pero el robot no se mueve | Baterías e interruptor de energía (paso 4). |

Más en la [página de solución de problemas](docs/pages/problemas.md).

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
  - `js/repl.js`: sube los archivos de texto en UTF-8 (el original escribía un byte por carácter, lo que rompía los programas con caracteres no ASCII como `°`).
  - `js/main.js`: corrige la URL base con la que se descargan los archivos de XRPLib, para que la actualización de la librería funcione cuando el editor se abre como `/index.html`.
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
