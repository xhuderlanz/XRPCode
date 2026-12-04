# Instalación

Hay dos cosas que instalar: **el editor** (en tu computador) y **la librería** (en el robot). Ambas se hacen una sola vez.

## Qué necesitas

- Un robot **XRP** con el firmware de XRPCode al día.
- **Google Chrome o Microsoft Edge**: el editor se conecta al robot con WebSerial, que otros navegadores no tienen.
- **Python 3** en el computador, solo para servir el editor en local. (Sirve cualquier otro servidor web estático.)

## 1. Abrir el editor

Desde la carpeta `XRPCode` de este fork:

```bash
python3 -m http.server 8080 --bind 127.0.0.1
```

Abre <http://127.0.0.1:8080/index.html> en Chrome. Esta documentación está en <http://127.0.0.1:8080/docs/index.html>.

> **Ojo**: abre siempre las páginas desde el servidor. Si abres `index.html` con doble clic, el navegador bloquea la conexión con el robot y no cargan los archivos.

## 2. Conectar el robot

Enciende el XRP, conéctalo por USB y pulsa **CONNECT XRP** en el editor. Elige el puerto del robot en la ventana del navegador.

## 3. Subir la librería al robot

La librería es un solo archivo: [pybricks_xrp.py](../pybricks_xrp/pybricks_xrp.py) (clic derecho → guardar enlace como…). Súbela así:

1. Menú **File ▸ Upload to XRP**.
2. Elige `pybricks_xrp.py`.
3. Cuando el editor pregunte la carpeta de destino, elige **`/lib`**.

> **Cuidado**: no la pongas dentro de `/lib/XRPLib`. XRPCode borra y reescribe esa carpeta cuando actualiza XRPLib, y se llevaría tu archivo.

## 4. Comprobar que funciona

En el panel **Shell** (abajo) escribe:

```python
import asyncio
import pybricks_xrp
```

Si no aparece ningún error, la librería y `asyncio` están listos. Si falla `import asyncio`, actualiza el firmware de MicroPython del XRP desde el editor.

## 5. Crear un programa de bloques

**File ▸ New File ▸ Blockly**. Verás la paleta de Pybricks a la izquierda. Sigue con [Tu primer programa](#/primer-programa).

## Actualizar la librería

Cuando cambie `pybricks_xrp.py`, repite el paso 3: el editor reemplaza el archivo del robot.
