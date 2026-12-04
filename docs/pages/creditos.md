# Licencias y créditos

> **Importante**: esta página resume las licencias que se revisaron en los archivos del proyecto. **No es asesoría legal.** Si vas a distribuir el fork, confirma las condiciones con las licencias completas.

## Este fork

Es un **trabajo derivado de XRPCode**, que tiene licencia **GNU GPL versión 3** (archivo `LICENSE`). Por eso los cambios de este fork (el aspecto de Pybricks, los bloques, el panel de Python y esta documentación) se distribuyen bajo la **GPL 3**, igual que `pybricks_xrp.py`, que además usa XRPLib, también GPL 3.

Si compartes el fork, la GPL 3 exige entregar el código fuente y mantener la misma licencia.

## Componentes que usa

| Componente | Licencia | Para qué |
|---|---|---|
| [XRPCode](https://github.com/Open-STEM/XRPCode) (Open-STEM) | GPL 3 | El editor sobre el que está hecho el fork |
| [XRP_MicroPython / XRPLib](https://github.com/Open-STEM/XRP_MicroPython) | GPL 3 | La librería del robot, sobre la que corre `pybricks_xrp` |
| [Blockly](https://developers.google.com/blockly) | Apache 2.0 | Los bloques |
| [marked](https://github.com/markedjs/marked) | MIT | Mostrar esta documentación |

## Sobre Pybricks

- Este proyecto **no usa código de Pybricks**. `pybricks_xrp.py` es una implementación propia que copia los **nombres** y el **comportamiento descrito en su [documentación pública](https://docs.pybricks.com)**.
- El texto de esa documentación y el código de Pybricks tienen licencia MIT, pero **las imágenes de sus bloques son "todos los derechos reservados"** y **no se copiaron**. Se usaron solo para medir tamaños, esquinas y colores. Los íconos de los bloques son dibujos propios.
- El editor de bloques de Pybricks es una función de pago de ese proyecto; **este fork no lo reemplaza ni lo copia**.

## Marcas

Pybricks, LEGO, SPIKE, XRP, Open-STEM, FIRST, WRO y los demás nombres son de sus dueños. Este proyecto **no está afiliado ni respaldado** por ninguno de ellos.

## Cómo contribuir

Si encuentras un error en la librería o en la documentación, lo más útil es un **informe de prueba en un robot real**: qué robot, qué programa, qué esperabas y qué pasó, con los números de las [pruebas de aceptación](#/calibrar).
