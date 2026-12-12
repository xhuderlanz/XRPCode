# Bloques Pybricks para XRP

Esta documentación es de un **fork de XRPCode** (el editor web del robot XRP) que agrega:

- **Bloques que se ven y se usan como los de Pybricks**: `set up`, `program`, `drive base drive straight`, `motor run at … by …`, `multitask until all done`, etc.
- **Una librería de Python, `pybricks_xrp`**, que hace que esos bloques funcionen en el XRP: motores con trayectorias que aceleran y frenan, base de tracción con giroscopio opcional y `multitask`.
- **Un panel de Python** (botón `</>` del editor) para ver el código que generan los bloques.

> **Probado en un solo robot real.** En él, un recorrido de 90 movimientos seguidos terminó a menos de 4 mm del inicio ([cómo se llegó ahí](#/precision)). Cada robot necesita sus propios valores: antes de usarlo en una competencia, sigue la guía de [calibración](#/calibrar).

## Cómo funciona

```text
Bloques  →  Python "estilo Pybricks"  →  pybricks_xrp.py  →  XRPLib  →  motores y sensores del XRP
 (editor)      (panel </>)              (en /lib del robot)   (de fábrica)
```

Los nombres que ves en el Python (`DriveBase`, `Motor`, `multitask`, `run_task`…) **no existen en el XRP de fábrica**: los escribimos en `pybricks_xrp.py`. Esa librería usa XRPLib solo para lo básico (leer encoders, dar potencia a un motor, leer el giroscopio y los sensores) y hace ella misma el control del movimiento. Los detalles están en [Diferencias con Pybricks y XRPLib](#/diferencias).

## Por dónde empezar

1. [Instalación](#/instalar): abrir el editor y subir la librería al robot (una sola vez).
2. [El robot XRP](#/hardware): qué conector es cada puerto.
3. [Tu primer programa](#/primer-programa): avanzar y girar con bloques.
4. Después, los bloques por tema: [base de tracción](#/drivebase), [motores](#/motors), [sensores](#/sensors), [esperar y multitask](#/wait-multitask).

## Qué incluye y qué no

| Incluido | No incluido (todavía) |
|---|---|
| Motores con encoder (4 puertos) y servos | Medir la posición de un servo |
| Base de tracción con y sin giroscopio | Sensor de color (el XRP no lo trae) |
| Sensor de distancia y sensores de línea | Bluetooth, control remoto, matriz de luces |
| `multitask`, tareas propias, cronómetro | Bloques para `move_by` y batería (solo Python) |
| Botón del XRP como botón de parada | |

La lista completa está en [Referencia de Python](#/api).
