# Diferencias con Pybricks y XRPLib

El Python se parece al de Pybricks, pero **por debajo es otra cosa**. Estas diferencias importan cuando hay que explicar por qué el XRP no se comporta exactamente como un robot de LEGO.

## Con Pybricks

| | Pybricks | Esta librería |
|---|---|---|
| Dónde corre el control | En el firmware del hub, en C, cada 5 ms | En MicroPython sobre XRPLib, cada 10 ms |
| Motores | Motores LEGO con encoder absoluto y modelo físico conocido | Motores del XRP con encoder relativo; no se conoce su modelo |
| Control del motor | Trayectoria + modelo + observador + PID | Trayectoria + PID con alimentación directa (más simple) |
| Multitask | En el intérprete, con `async` | `asyncio` de MicroPython (cooperativo) |
| Posición al iniciar | El encoder absoluto dice el ángulo real del eje | El ángulo empieza en 0 al crear el `Motor` |
| `load()` | Par en mNm | Porcentaje de potencia |
| `stalled()` | Por par y velocidad | Por potencia máxima y velocidad casi nula |
| Sensor de color y otros | Sí | No existen en el XRP |
| Calibración | De fábrica | La haces tú ([Calibrar el robot](#/calibrar)) |

Lo que **no cambia** para quien programa: los nombres de las clases y funciones, el orden y el significado de los parámetros, `then`/`wait`, el giro positivo hacia la derecha y la forma de usar `multitask`.

### Lo que esto significa en la práctica

- **No esperes la precisión de un motor LEGO.** Los motores del XRP no tienen encoder absoluto y su holgura y desgaste son los de cualquier motorreductor de uso general. Lo que la librería sí puede dar es una trayectoria suave y un control repetible; la precisión final depende del robot.
- **No hay encoder absoluto**: si apagas el robot con el brazo levantado, al encender el ángulo vuelve a 0 y no lo sabe. Busca el cero con `run_until_stalled`.

## Con XRPLib

XRPLib es la librería de fábrica del XRP. **Se puede seguir usando** en el mismo robot, incluso dentro de un programa de bloques, y para tareas sencillas es más simple:

| | XRPLib | `pybricks_xrp` |
|---|---|---|
| Unidades | cm y esfuerzo (−1 a 1) | mm, °, °/s |
| Movimiento | `drivetrain.straight(20, 0.5)`: espera a terminar | `await drive_base.straight(200)` |
| Hacer dos cosas a la vez | No | `multitask` |
| Aceleración controlada | No | Sí |
| `then` (sujetar, frenar, soltar) | No | Sí |
| Servos | Sí | No |
| Funciones bloqueantes | Sí (`time.sleep`) | **Prohibido** (usa `await wait`) |

> **Cuidado**: **no mezcles las dos formas sobre los mismos motores** en el mismo programa. Mientras `pybricks_xrp` controla un motor, XRPLib no debe darle órdenes de movimiento. Para los servos, usa XRPLib: no están en `pybricks_xrp`.

## Con los bloques originales de XRPCode

La paleta de Pybricks **reemplaza** a la paleta original del XRP en el editor. Un programa viejo hecho con los bloques originales sigue generando su Python, pero esos bloques ya no aparecen en la paleta para agregarlos.
