# Referencia de Python

Todo lo que ofrece `pybricks_xrp`. Se importa con una línea y trae todos los nombres:

```python
from pybricks_xrp import *
```

Las funciones marcadas con `async` se usan con `await`. Los argumentos con `=` son opcionales.

## Constantes

| Nombre | Valores |
|---|---|
| `Port` | `A`, `B`, `C`, `D` (los 4 motores del XRP) |
| `Direction` | `CLOCKWISE` (1), `COUNTERCLOCKWISE` (−1) |
| `Stop` | `COAST` (suelto), `BRAKE` (frenado), `HOLD` (sujeto), `NONE` (sin frenar), `COAST_SMART` (igual que `COAST`) |
| `Button` | `CENTER` |
| `Side` | `LEFT`, `RIGHT`, `MIDDLE` |
| `Color` | `NONE`, `RED`, `ORANGE`, `YELLOW`, `GREEN`, `CYAN`, `BLUE`, `VIOLET`, `MAGENTA`, `WHITE` |

## `Motor(port, positive_direction=Direction.CLOCKWISE, gears=None, reset_angle=True, counts_per_rev=None, reverse_encoder=False)`

| Método | Descripción |
|---|---|
| `angle()` | Ángulo en °. |
| `speed()` | Velocidad en °/s (la ventana de promedio de Pybricks se ignora). |
| `load()` | Esfuerzo actual, en % de la potencia (no mNm). |
| `stalled()` | `True` si está bloqueado. |
| `done()` | `True` cuando terminó la maniobra. |
| `reset_angle(angle=0)` | Fija el ángulo actual. |
| `stop()`, `brake()`, `hold()` | Soltar, frenar, sujetar. |
| `dc(duty)` | Potencia directa, −100 a 100 %. |
| `run(speed)` | Gira sin parar a °/s (no espera). |
| `async run_angle(speed, rotation_angle, then=Stop.HOLD, wait=True)` | Gira ese ángulo. |
| `async run_target(speed, target_angle, then=Stop.HOLD, wait=True)` | Va a un ángulo absoluto. |
| `async run_time(speed, time, then=Stop.HOLD, wait=True)` | Gira durante `time` ms. |
| `async run_until_stalled(speed, then=Stop.COAST, duty_limit=None)` | Gira hasta bloquearse; devuelve el ángulo. |
| `track_target(target_angle)` | Sigue un ángulo de forma continua. |
| `set_encoder(counts_per_rev=None, reverse=False)` | Configura el encoder de un motor que no es del XRP (cuentas por vuelta y sentido del conteo). El ángulo vuelve a 0. |
| `async calibrate()` | Mide la velocidad máxima a 100 % y deja `control.max_speed` en el 90 %. Con el robot levantado. Si el motor casi no gira (< 100 °/s) no cambia nada. Devuelve la velocidad medida. |

`Motor.control` tiene:

| Método | Parámetros | Por defecto |
|---|---|---|
| `limits(speed=, acceleration=, torque=)` | °/s, °/s², % de potencia | 1000, 2000, 100 |
| `pid(kp=, ki=, kd=)` | ganancias | 0,012; 0,04; 0,0016 |
| `target_tolerances(speed=, position=)` | °/s, ° | 50, 3 |
| `stall_tolerances(speed=, time=)` | °/s, ms | 20, 200 |

Sin argumentos, cada método devuelve los valores actuales.

## `DriveBase(left_motor, right_motor, wheel_diameter, axle_track)`

| Método | Descripción |
|---|---|
| `async straight(distance, then=Stop.HOLD, wait=True)` | Avanza `distance` mm. |
| `async turn(angle, then=Stop.HOLD, wait=True, absolute=False)` | Gira `angle` ° (derecha positivo); `absolute=True` gira hasta ese rumbo. |
| `async arc(radius, angle=None, distance=None, then=Stop.HOLD, wait=True)` | Curva. Radio positivo: a la derecha. Da `angle` **o** `distance`. |
| `async curve(radius, angle, then=Stop.HOLD, wait=True)` | Igual que `arc(radius, angle=...)`. |
| `async move_by(dx, dy, then=Stop.HOLD)` | Va a un punto (mm): gira y avanza. |
| `drive(speed, turn_rate)` | Avanza sin parar a mm/s y °/s (no espera). |
| `stop()`, `brake()`, `hold()` | Soltar, frenar, sujetar la base. |
| `distance()`, `angle()` | Distancia (mm) y ángulo (°) desde el último `reset`. |
| `state()` | `(distancia, velocidad, ángulo, velocidad de giro)`. |
| `reset(distance=0, angle=0)` | Fija valores. **Detiene la base.** |
| `settings(straight_speed=, straight_acceleration=, turn_rate=, turn_acceleration=, reverse_acceleration=)` | Velocidades y aceleraciones; sin argumentos devuelve los cuatro. Cada aceleración puede ser un número o `(arrancar, frenar)`. `reverse_acceleration` son los valores propios para ir hacia atrás. |
| `use_gyro(use_gyro)` | `True` usa el giroscopio. |
| `done()`, `stalled()` | Maniobra terminada; ruedas bloqueadas. |

## Sensores

| Clase | Método | Descripción |
|---|---|---|
| `UltrasonicSensor(port=None)` | `distance()` | Distancia en mm. |
| `LightSensor(side=Side.LEFT, black=0, white=100)` | `reflection()`, `raw()`, `calibrate(black, white)` | Luz reflejada: 0 (negro) a 100 (blanco), corregida con lo que lee ese sensor sobre tu negro y tu blanco. `raw()` es la lectura sin corregir. Solo `Side.LEFT` y `Side.RIGHT`. |
| `StopWatch()` | `time()`, `pause()`, `resume()`, `reset()` | Cronómetro en ms. |

## `Servo(port)`

`port`: `Port.S1` a `Port.S4`. Ángulos de 0 a 200°.

Los movimientos aceptan `then=` (`Stop.HOLD`, `Stop.BRAKE` y `Stop.NONE` lo dejan sujeto; `Stop.COAST` lo suelta al llegar) y `wait=`.

| Método | Descripción |
|---|---|
| `await run_target(speed, target_angle, then=Stop.HOLD, wait=True)` | Va al ángulo a `speed` °/s. Con `speed=0` salta y espera según `SERVO_SPEED`. |
| `await run_angle(speed, rotation_angle, then=Stop.HOLD, wait=True)` | Gira desde el último ángulo enviado. |
| `await run_time(speed, time, then=Stop.HOLD, wait=True)` | Se mueve a `speed` °/s (con signo) durante `time` ms; se para en los límites. |
| `run(speed)` | Se mueve a `speed` °/s sin esperar, hasta el límite o hasta otra orden. |
| `track_target(target_angle)` | Salta al ángulo al instante, sin esperar. |
| `hold()` / `brake()` | Para y se queda haciendo fuerza en el ángulo actual. |
| `stop()` | Lo suelta (sin fuerza). |
| `reset_angle(angle)` | Indica dónde está el servo, sin moverlo; el primer movimiento sale suave. |
| `angle()` | Último ángulo enviado (el servo no mide su posición). |
| `speed()` | °/s con que se mueve ahora (0 si está quieto). |
| `done()` | `True` si no se está moviendo. |

## `XRPHub()`

| Atributo | Métodos |
|---|---|
| `hub.imu` | `heading()` (° continuo, sube a la derecha), `reset_heading(angle=0)`, `set_scale(factor)` (corrige la escala, al principio del programa) |
| `hub.buttons` | `pressed()` → conjunto con `Button.CENTER` si está pulsado; `async wait_for_press()` espera una pulsación (y que se suelte) sin que el botón detenga el programa |
| `hub.light` | `on(color=Color.WHITE)`, `off()` |
| `hub.speaker` | `async beep(frequency=500, duration=100)` |
| `hub.battery` | `voltage()` en mV |
| `hub.system` | `set_stop_button(button)`; `None` desactiva el botón de parada |

## Funciones

| Función | Descripción |
|---|---|
| `async wait(time)` | Espera `time` ms **sin bloquear** las demás tareas. |
| `async multitask(*tareas, race=False)` | Ejecuta varias tareas a la vez; devuelve la lista de resultados. `race=True`: termina con la primera y cancela el resto. |
| `run_task(tarea)` | Ejecuta el programa principal **una vez**, detiene todo al final y cuando se pulse el botón. No se puede anidar. |
| `run_with_button(main, led=True)` | Programa controlado con el botón del XRP: **empieza** al pulsarlo, se **detiene** al pulsarlo otra vez y se **ejecuta de nuevo** con otra pulsación. Cuando el programa termina solo, termina también (con `repeat=True` vuelve a esperar el botón). `main` es la función `async`, sin paréntesis. Ver [Hub](#/hub/empezar-detener-y-repetir-con-el-boton). |
| `stop_program()` | Termina el programa (`raise SystemExit`). |

## Constantes del módulo

| Nombre | Valor | Para qué |
|---|---|---|
| `LOOP_MS` | 10 | Periodo del control de los motores, en ms. |
| `XRP_COUNTS_PER_REV` | 585 | Cuentas por vuelta que XRPLib supone para el motor del XRP. Con `Motor(counts_per_rev=...)` se corrige para otros motores ([El robot XRP](#/hardware/otros-motores-por-ejemplo-tt-con-encoder)). |
| `HEADING_SIGN` | −1 | Sentido del giroscopio ([Calibrar](#/calibrar)). |
| `SERVO_SPEED` | 400 | °/s que se supone tarda un servo cuando salta de golpe (para esperar a que llegue). |
| `GYRO_SCALE` | 1,0 | Multiplica el rumbo del giroscopio para corregir su error de escala ([Calibrar](#/calibrar/el-cuadrado-no-cierra-no-vuelve-al-punto-de-partida)). |

## Lo que no está

- Sensor de color, Bluetooth, control remoto, matriz de luces, `Remote`, `Ble`.
- `maybe_async`, `run_task()` sin argumentos, `Motor.model`.
- Medir la corriente de los motores. `load()` es el porcentaje de potencia, no el par.
