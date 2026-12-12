# Bitácora del proyecto

Cuaderno de progreso y desarrollo del fork de XRPCode con bloques estilo Pybricks. Aquí se anota **qué se hizo, qué se midió y qué falta**. El detalle técnico de cada cambio está en [CHANGELOG-FORK.md](CHANGELOG-FORK.md); la explicación para usuarios, en [docs/pages/](docs/pages).

**Cómo usar este archivo:** al terminar algo, pásalo de la lista de pendientes a la bitácora con su fecha. Las medidas van con el número y con cómo se midió.

---

## Estado actual (2026-12-11)

- **Qué es:** un editor de bloques estilo Pybricks para el XRP, una librería de Python (`pybricks_xrp`) con los mismos nombres que Pybricks, y documentación en español. Pensado para equipos de WRO RoboMission Elementary que ya conocen Pybricks.
- **Dónde está:** `/Users/prueba/Documents/ai stuff/xrp/XRPCode`
- **Lo que funciona en el robot real:** la ruta de prueba de 90 movimientos seguidos termina a menos de 4 mm del inicio, y a unos 5 mm con el programa del usuario.
- **Sensor de línea:** el robot ya sigue una línea de cinta negra con `follow_line`, a 330 mm/s, pasando por el centro. Falta aclarar un exceso de distancia (ver Pendientes).
- **Lo que no se ha hecho en el robot real:** la calibración completa con `calibrar_robot.py`, el servo, y la lectura de la batería.
- **En git:** todo lo de los días 9 a 11 de diciembre está **sin subir**. El usuario sube él mismo los cambios; los mensajes de commit se escriben sin línea de coautor.

### El robot de las medidas

| Dato | Valor |
|---|---|
| Placa | XRP con RP2350, 8 MB de memoria. Nombre Bluetooth: XRP-bc2ec |
| Motores | TT de Yahboom con encoder |
| Ruedas | LEGO, 61 a 62 mm de diámetro, 20 mm de ancho, 170 mm entre centros |
| Baterías | 2 × 18650 |
| Peso | Rueda loca (100 mm) y batería (35 mm) **delante** del eje de las ruedas motrices |
| Superficie | Lona tipo WRO |

### Valores calibrados de ese robot

| Valor | Cifra |
|---|---|
| Cuentas del encoder por vuelta | **2535**, encoder invertido |
| Diámetro de la rueda | 61,4 mm |
| Separación efectiva entre ruedas | 159 mm |
| Factor del giroscopio | 0,9955 |
| Velocidad máxima de los motores | 2400 en los dos |
| Velocidad de rectas / giros | 2000 mm/s / 200 °/s |
| Aceleración de rectas | **800 para arrancar y frenar, en los dos sentidos** |
| Aceleración de giros | arrancar 1000, frenar 400 |

---

## Lo que se ha hecho

### Antes del 9 de diciembre (ya subido a git)
- Bloques estilo Pybricks, con su aspecto, su paleta y su generador de Python.
- Librería `pybricks_xrp.py`: `Motor`, `DriveBase`, `multitask`, `run_task`, `StopWatch`, `XRPHub`.
- Simulador del XRP y pruebas en el ordenador.
- Documentación en español, con los bloques dibujados en vivo.
- Modo con botón: pulsar para empezar, para detener y para repetir.
- Motores TT de Yahboom, giroscopio por FIFO, ajuste final de los giros, conexión automática por USB.
- Corrección del rumbo con el giroscopio en las rectas, y limpieza de memoria en los `wait`.

### 9 a 11 de diciembre: de "se mueve" a "llega a donde debe"

**1. Encoder y ruedas**
- Las cuentas de la ficha (2340) estaban mal; las reales son **2535**. Se midió con una marca en la rueda y 10 vueltas: con 2340 daba 9,24 vueltas.
- Con las cuentas bien, la rueda es de 61,4 mm, que coincide con la regla. Antes había que poner 56,7 mm para compensar.

**2. Giros**
- La separación efectiva entre ruedas es **159 mm**, no los 170 de la regla.
- El giroscopio tenía un error de escala: factor **0,9955**. Nuevo bloque `gyro scale` en `set up` y `hub.imu.set_scale()`.
- 24 giros de 90° terminan a menos de 1°.

**3. Aceleración de arranque y de frenada por separado**
- `settings(straight_acceleration=(arrancar, frenar))`, como en Pybricks, y `reverse_acceleration` para ir hacia atrás.
- Bloques `drive start + brake`, `turn start + brake` y el de `set up` con los cuatro valores. El robot elige solo los que tocan según el sentido, para que los niños no tengan que hacerlo.

**4. Tirones en pleno movimiento**
- Causa: la limpieza automática de memoria congelaba el control 0,19 s cada ~19 s, a veces en medio de una recta.
- Arreglo: la librería limpia la memoria **entre movimientos, con el robot quieto**. De 4 congelamientos en 10 repeticiones a ninguno.

**5. Pausas entre movimientos**
- Después de cada recta se esperaban de 0,12 a 0,20 s a que las ruedas quedaran exactas.
- Arreglo: con las ruedas a menos de 5° del final, el programa sigue (`CHAIN_TOL`). Los giros sí esperan. Espera media: 35 ms.

**6. Resbalones al frenar**
- Los encoders no ven que el robot resbale. Se midió desde fuera, con regla y con el sensor de distancia.
- Frenar a 1750 yendo hacia atrás resbalaba ~4,5 mm por movimiento (9,2 mm por repetición en la prueba de dos tramos). Con 800: 0,2 mm.
- Trampa: la prueba de ida y vuelta de 250 mm salía bien con valores malos porque los errores se tapaban. Se prueba con la ida en un tramo y la vuelta en dos.

**7. Ruedas sucias**
- Limpiar las ruedas bajó el corrimiento de lado de **15 a 20 mm a menos de 4 mm**, con los mismos valores.

**8. Sensor de distancia**
- Fallo de XRPLib: tras ~9 minutos sin usarse, el sensor repetía una medida vieja. La librería ahora lo detecta y mide de nuevo.

**Resultado:** la ruta de referencia (9 movimientos × 10 repeticiones, sin pausas) pasó de **117 mm atrás y 11 a un lado** a **menos de 4 mm en los dos ejes**.

### Calibración
- Programa [calibrar_robot.py](pybricks_xrp/examples/calibrar_robot.py): calibra desde cero cualquier robot con esta placa, por etapas (encoder, rectas, giros, cuadrados). Pregunta los datos en el Shell y al final imprime el programa con los valores.
- Probado en simulación con tres robots de medidas conocidas ([test_calibrar.py](pybricks_xrp/simulacion/test_calibrar.py)); encontró los valores correctos en los tres.
- En el robot real solo se revisó que las preguntas funcionan. Al usarlo, el usuario encontró que la etapa 1 no dejaba claro que había que **contar las vueltas** y el motor giraba muy rápido. Se corrigió: instrucción destacada, pitidos, giro lento y sin valor por defecto.
- Se aclaró la pregunta del espacio libre.

### Sensor de línea (11 de diciembre)
- **Librería:** `LightSensor(side, black=, white=)` corrige cada sensor con lo que lee sobre tu negro y tu blanco (0 = tu línea, 100 = tu suelo), con `raw()` y `calibrate()`. Solo `Side.LEFT` y `Side.RIGHT`: la placa no tiene sensor central. Método `DriveBase.follow_line(left, right, distance, speed, gain, then, deadband)`.
- **Bloques:** `light sensor` con `black` y `white`; bloque nuevo `follow line` en Base de tracción (una entrada por fila: esta versión de Blockly no tiene fila final).
- **Programas:** [calibrar_sensor_linea.py](pybricks_xrp/examples/calibrar_sensor_linea.py) (mide blanco y negro con el robot quieto, y **pide tapar el sensor de tu izquierda para saber qué `Side` es cuál**), [prueba_linea.py](pybricks_xrp/examples/prueba_linea.py) (seguir una línea en Python antes de usar el bloque) y [seguir_linea_distancia.py](pybricks_xrp/examples/seguir_linea_distancia.py).
- **Valores del robot del usuario:** su sensor izquierdo es `Side.RIGHT` y el derecho `Side.LEFT` (XRPLib los llama al revés en este montaje). Última calibración: izquierdo negro 13, blanco 25; derecho negro 11, blanco 28. Contraste bajo (12 y 17 puntos): el blanco de la lona devuelve poca luz. Línea de 20 mm y sensores a 23 mm entre sí.
- **Ajustes que salieron de probar:**
  - `deadband=8`: un sensor con casi nada de negro cuenta como blanco puro, para que una diferencia mínima entre sensores no tuerza el robot.
  - Con tramos encadenados (`Stop.NONE`) el robot ya no calcula un frenado que no hace: se quedaba corto en cada tramo.
  - `FOLLOW_LAG = 0.04 s`: las ruedas van detrás de su referencia; `follow_line` empieza a frenar antes. El valor salió del simulador, no se midió en el robot.
  - `prueba_linea.py` calcula cuánto falta con la distancia real, para que los milímetros no se acumulen entre tramos.
- **Probado en el robot:** `drive()` (117 mm y 60,1° en 2 s con `drive(60, 0)` y `drive(60, 30)`); seguir la línea a 60 y 120 mm/s; la recta normal `straight(400)` a 330 mm/s da 395 a 400 mm con regla.

### Documentación
- Página nueva [precision.md](docs/pages/precision.md): los 8 problemas, cómo se midió cada uno y cómo se arregló.
- [calibrar.md](docs/pages/calibrar.md) empieza ahora con la calibración guiada. [drivebase.md](docs/pages/drivebase.md), [setup.md](docs/pages/setup.md), [hardware.md](docs/pages/hardware.md), [inicio.md](docs/pages/inicio.md) e [instalar.md](docs/pages/instalar.md) se actualizaron. [sensors.md](docs/pages/sensors.md), [setup.md](docs/pages/setup.md), [drivebase.md](docs/pages/drivebase.md), [api.md](docs/pages/api.md) y [hardware.md](docs/pages/hardware.md) explican el sensor de línea y `follow line`.

---

## Lo que se aprendió

- **Un número mal en un lado se "arregla" en el otro.** Si hay que poner un diámetro muy distinto del que se mide con la regla, sospechar de las cuentas del encoder.
- **Los encoders no ven los resbalones.** Para medirlos hace falta algo de fuera: regla o sensor de distancia (error de ~5 mm).
- **Las pruebas simétricas engañan.** Ida y vuelta iguales esconden los errores que se compensan.
- **Más suave no siempre es mejor.** Frenar a 500 corregía el lado pero dejaba el robot 16 mm atrás. Lo mejor fue 800 en todo, y además tiene el pico de velocidad a la mitad del recorrido.
- **Limpiar las ruedas es la mejora más barata** y cambia más que cualquier ajuste.
- **La memoria de 8 MB se llena en ~19 s.** Hay que decidir cuándo se limpia, porque limpiar cuesta unos 0,1 s y no depende de cuánta basura haya.
- **Una pausa de 0,15 s entre movimientos no es del control:** era esperar el ajuste final.
- **Los programas de prueba también deben llevar la configuración de los motores del robot** (`set_encoder(2535, True)`, límite de velocidad). Sin eso, el control corrige al revés y el robot sale disparado: pasó el 11 de diciembre, a 8 metros en 2 segundos.
- **Con dos sensores y la línea entre ellos, en el espacio del medio no hay información** (los dos leen blanco). Con 23 mm entre sensores y una línea de 20 mm solo quedan 1,5 mm de holgura por lado.
- **Una diferencia pequeña entre dos sensores mal calibrados tuerce al robot.** Por eso `deadband`.
- **No suponer qué sensor es el de la izquierda:** que el programa se lo pregunte al usuario (tapando uno) y lo deduzca.
- **La base puede decir 403 mm y la regla 430:** los encoders no ven todo. Siempre contrastar con regla, midiendo desde el mismo punto del robot.
- **XRPLib tiene fallos propios** (sensor de distancia, lectura de batería). No dar por buena una lectura sin comprobarla.

---

## Pendientes (To-do)

### En curso
- [ ] **Probar `calibrar_robot.py` completo en el robot real.** Poner 2340 como dato de fábrica y ver si encuentra cerca de 2535, 61,4 mm, 159 mm y 0,9955.
  - [ ] Etapa 1: comprobar que ahora se entiende lo de contar las vueltas.
  - [ ] Etapa 2: comprobar que la ida y vuelta de dos formas distintas da los mismos números que a mano.
  - [ ] Etapa 3: comprobar que alinear el robot a mano sin levantarlo es práctico.
  - [ ] Etapa 4: comprobar que los cuadrados cierran.
  - [ ] Anotar cuánto tarda en total (se estimaron 20 a 30 minutos).
- [ ] **Aclarar el exceso de distancia al seguir la línea a 330 mm/s.** La base dice 403 mm y la regla 430 a 440, mientras que `straight(400)` a la misma velocidad da 395 a 400 con regla. Siguiente prueba (pausada): `drive(330, 0)` en recta, sin sensores, con el mismo cálculo de frenado, y medir con regla desde el borde delantero de una rueda antes y después.
  - Si da ~400: el exceso viene de corregir con los sensores (zigzag, resbalón) o de cómo se mide.
  - Si da ~430: el robot resbala al frenar con `drive()`; ajustar aceleración o `FOLLOW_LAG`.
- [ ] **Subir `pybricks_xrp.py` a `/lib`** (cambió: `deadband`, `FOLLOW_LAG`, tramos encadenados).
- [ ] **Línea con el bloque `follow line`:** cuando `prueba_linea.py` quede bien, armar el programa con bloques con los mismos valores (lados, `black`/`white`, velocidad, `gain`). Falta añadir `deadband` al bloque.
- [ ] **Sensor de línea, ajustes en el robot:**
  - [ ] Subir la velocidad de 120 a 330 mm/s y ver si hace zigzag (bajar `gain` a 0,3) o se sale en curvas (subir a 0,8).
  - [ ] Mejorar el contraste: medir la altura de los sensores al suelo (ideal 5 a 10 mm). Hoy el blanco lee 25 a 29 y el negro 11 a 13.
  - [ ] Probar una curva y una línea perdida. Idea: guardar la última dirección en que se vio la línea y seguir hacia ese lado.
  - [ ] Idea: agregar un término derivativo (D) a `follow_line`; con solo P el robot tiende a oscilar al subir la velocidad.
- [ ] **Protección de los motores:** parar si las ruedas superan por mucho la velocidad pedida (el caso del encoder mal configurado).

### Próximos
- [ ] Subir a `/lib` la última `pybricks_xrp.py` (cambió varias veces estos días).
- [ ] Pasar los parámetros que los niños no deberían tocar (velocidades máximas, velocidad de rectas y giros, aceleración de giros) al bloque de `set up`, para que en `program` solo pongan movimientos. Se ofreció y no se decidió.
- [ ] **Voltaje de la batería:** XRPLib 2.1.3 no tiene `get_battery_voltage()`, así que la compensación para 18650 no actúa. Hace falta un multímetro para validar una lectura.
- [ ] **Servo:** probarlo en un servo real. Hasta ahora solo en simulación y en el editor.
- [ ] Guardar en `examples/` la prueba de 10 repeticiones con el sensor de distancia contra la pared (la usada estos días está en una carpeta temporal).
- [ ] Guardar en el proyecto la herramienta que corre programas por Bluetooth desde el Mac (`xrp_ble.py` y su entorno con `bleak`), que ahora está en una carpeta temporal.
- [ ] `diagnostico_rectas.py` y `diagnostico_deslizamiento.py` todavía usan `EJE = 168`; poner 159.
- [ ] Probar el robot con otra batería y con otra superficie para ver cuánto cambian los valores.

### Ideas, sin decidir
- [ ] Curva en S (la aceleración sube y baja poco a poco), solo si 800 constante todavía se ve brusco. Costaría ~25 % más de tiempo.
- [ ] Hacer la calibración con bloques, no solo con el programa de Python.
- [ ] Un bloque para encadenar maniobras (`then continue`) sin que se pare entre recta y recta.
- [ ] Comparar el robot con los SPIKE gastados con las mismas pruebas de aceptación.

### Reglas del trabajo
- Responder en español.
- **No hacer commit ni push.** Solo sugerir el mensaje del commit, sin línea de coautor.
- Antes de lanzar una prueba que mueve el robot, explicar la ruta y el espacio que necesita.
- Antes de calibrar o medir: limpiar las ruedas.

---

## Cómo probar

Desde `pybricks_xrp/simulacion` (solo hace falta Python 3):

```bash
python3 test_pybricks_xrp.py      # librería, motores, base, giroscopio
python3 test_programa_bloques.py  # el Python que generan los bloques
python3 test_ejemplos_docs.py     # los ejemplos de la documentación
python3 test_calibrar.py          # la calibración completa, con robots de medidas conocidas
```

Todas deben terminar en `ALL OK`.

Para ver la documentación: `python3 -m http.server 8080 --bind 127.0.0.1` dentro de `XRPCode`, y abrir <http://127.0.0.1:8080/docs/index.html>.

---

## Registro por día

### 2026-12-11
- **Sensor de línea en bloques y en el robot:** ver la sección "Sensor de línea". Primero en simulación, luego en el robot real: el robot siguió la línea a 60 y 120 mm/s y pasó por el centro con los lados bien asignados.
- **Incidente:** el diagnóstico de `drive()` salió disparado hacia atrás (8 metros en 2 s) y se chocó. Causa: mis programas de prueba no configuraban los motores del usuario (encoder invertido, 2535 cuentas). `drive()` estaba bien. Ahora todos los programas de prueba llevan esa configuración.
- **Lados de los sensores:** XRPLib llama `RIGHT` al sensor que está a la izquierda del usuario en este robot. `calibrar_sensor_linea.py` lo detecta. También se bajó su límite de contraste: antes paraba con menos de 15 puntos de diferencia, ahora solo con menos de 8 y avisa con menos de 20.
- **Exceso de distancia a 330 mm/s:** el simulador reproducía el exceso (acumulación entre tramos y frenado tardío) y se corrigió; en el robot la base ya da 403 mm, pero la regla da 430 a 440. Sin resolver: ver Pendientes.
- **Calibración del robot:** etapa 1 más clara (contar vueltas, pitidos, giro lento) y pregunta del espacio libre explicada.
- Revisadas las preguntas del calibrador en el robot real, sin mover nada.
- Escrita esta bitácora.
- Pruebas en el robot pausadas hasta mañana.

### 2026-12-10
- Medido el encoder real (2535), la rueda (61,4), el eje (159) y el giroscopio (0,9955).
- Aceleraciones por separado y automáticas según el sentido.
- Encontrados y arreglados: congelamientos de memoria, pausas entre movimientos, resbalón al frenar hacia atrás, sensor de distancia con medida vieja.
- Descubierto que las ruedas sucias causaban el corrimiento de lado.
- Primer programa de calibración y página de documentación `precision.md`.

### 2026-12-09
- Primeras pruebas de ida y vuelta con regla y con el sensor de distancia.
- Aceleraciones asimétricas: de 83 mm a 5 mm de corrimiento.

### 2026-12-03
- Primera versión del fork: bloques, librería, simulador y documentación. Primera prueba en un XRP real: se mueve.
