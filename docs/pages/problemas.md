# Solución de problemas

## El programa da `ImportError` o `ModuleNotFoundError: pybricks_xrp`

La librería no está en el robot. Súbela a `/lib`: [Instalación](#/instalar). Comprueba en el Shell con `import pybricks_xrp`.

## `import asyncio` falla

El firmware de MicroPython del XRP es antiguo. Actualízalo desde el editor.

## `UnicodeError` al pulsar RUN

El editor subía los archivos con un byte por carácter, y los bloques guardan símbolos como `°` y `²` al final del programa. Este fork ya lo corrige (`js/repl.js` sube en UTF-8). Si el archivo ya se guardó en el robot con la versión antigua, sigue dañado: RUN solo vuelve a guardar los programas con cambios sin guardar. Recarga la página (Cmd+Shift+R), guarda el programa otra vez con **File ▸ Save** (o cambia cualquier valor de un bloque) y pulsa RUN.

## `SyntaxError: 'await' outside function`

Un bloque de movimiento o de espera quedó dentro de **`set up`**, que va en el nivel principal del programa, donde `await` no se puede usar. En `set up` solo van motores, base y sensores. Los movimientos y esperas, como `wait for button press`, van **debajo de `program`**. Este fork ya saca esos bloques de `set up` y los ignora al generar el código; si ves el error, recarga el editor (Cmd+Shift+R).

## `AttributeError: '_Buttons' object has no attribute 'wait_for_press'` (o parecido)

El robot tiene una versión **antigua** de `pybricks_xrp.py`. Cada vez que cambia la librería hay que subirla de nuevo: **File ▸ Upload to XRP**, carpeta `/lib` ([Instalación](#/instalar)).

## Pulso RUN y el robot no hace nada

Es lo normal con el modo por defecto: el programa **espera el botón del XRP**. Pulsa el botón del robot (el LED de la placa está encendido mientras espera). Si prefieres que corra al pulsar RUN, agrega en `set up` el bloque `run program` y elige `once, when RUN is pressed` ([Set up y program](#/setup/modo-de-ejecucion)).

## El botón del robot no hace nada

1. **Mira el Shell tras pulsar RUN.** Con la librería al día, el programa imprime `[boton] Esperando el boton del XRP para empezar...`, luego `Programa iniciado` y `Programa detenido con el boton`.
2. Si en cambio sale `NameError: name 'run_with_button' isn't defined` o un `AttributeError`, el robot tiene una versión **antigua** de `pybricks_xrp.py`: súbela de nuevo a `/lib` ([Instalación](#/instalar)).
3. Si imprime que espera pero el botón no responde, comprueba que pulsas el botón **USER** de la placa (no **RESET** ni **BOOTSEL**), y prueba la lectura del botón. Detén el programa con **Stop** en el editor y escribe en el Shell:

```python
from XRPLib.board import Board
import time
b = Board.get_default_board()
for i in range(50):
    print(b.is_button_pressed())
    time.sleep(0.2)
```

   Mientras corre, pulsa el botón: debe imprimir `True` mientras lo mantienes apretado.

## Con el botón empieza y detiene, pero a la tercera pulsación no hace nada

Mira el Shell después de detenerlo: debe imprimir `[boton] Esperando el boton del XRP para empezar...` y, al pulsar, `Programa iniciado (vez 2)`. Si aparece el segundo mensaje pero el robot no se mueve, busca arriba un texto `[control] error…` o un traceback y pégalo en un informe. Si no aparece ninguno de los dos, el programa se detuvo del todo: vuelve a pulsar RUN.

## El robot tarda 1 o 2 segundos en empezar a moverse

- **La primera vez que se usa el giroscopio**, XRPLib lo crea y lo **calibra** (cerca de 1 segundo, con el robot quieto). Pasa con `use gyro` o con los bloques `get heading` y `reset heading`. Es normal, solo ocurre una vez por encendido, y el robot debe estar quieto.
- Antes de esta corrección, el modo con botón también activaba el giroscopio al empezar aunque no se usara; ahora no lo toca si el programa no lo usa. Sube la librería nueva si tu robot aún tarda al pulsar el botón sin usar el giroscopio.
- Además, el botón espera a que lo **sueltes** (unas décimas de segundo) antes de empezar.

## Hay una pausa entre un movimiento y el siguiente

La librería espera a que el robot **llegue** al punto antes de seguir. Si los motores van más lentos que lo planeado, el plan termina y el robot sigue unos instantes alcanzándolo. Lo más común es que la **velocidad máxima de los motores** (1000 °/s por defecto) sea mayor que la real: mídela con `calibrate()` ([Calibrar el robot](#/calibrar)). Para encadenar movimientos sin detenerte, usa `then continue`. Puedes medir cuánto tarda un movimiento con un cronómetro:

```python
reloj = StopWatch()
await drive_base.straight(300)
print("straight 300:", reloj.time(), "ms")    # a 200 mm/s deberia ser cerca de 1770 ms
```

## Con baterías 18650 hay pausas en los giros y se enciende la luz LOW VOLT

La luz `LOW VOLT` se conecta al regulador de 5 V de la placa y se enciende cuando el voltaje de entrada cae por debajo del que la placa necesita ([Baterías](#/hardware/baterias)). Si se enciende de vez en cuando, **el voltaje se hunde cuando los motores piden corriente**, justo al arrancar un giro, y la placa o el controlador de motores se quedan un instante sin energía: de ahí la pausa.

- **Mira el voltaje en reposo.** Dos celdas de Li-ion llenas dan **8,2 a 8,4 V**. **6,8 V** son unos 3,4 V por celda, es decir, **casi descargadas**: cárgalas.
- **Celdas de poca corriente o con protección que corta:** las celdas con circuito de protección pueden cortar un instante con picos de corriente. Prueba con celdas de **alta descarga** (10 A o más), cables gruesos y buenos contactos en el portapilas.
- **Prueba de separación:** repite el giro con **4 pilas AA nuevas**. Si la pausa desaparece, es la alimentación. Si sigue, es el control.
- **Reduce los picos:** baja `turn acceleration` (por ejemplo a 400 °/s²) y `turn speed` (por ejemplo a 100 °/s).
- **Mide con el programa `prueba_giros.py`** con `USAR_GYRO = False`: si sin giroscopio la pausa sigue, no es el giroscopio.

## El robot avanza o gira a trompicones (en ráfagas)

No tiene una sola causa. Las más probables, y cómo separarlas:

1. **Voltaje que se hunde.** Si la luz `LOW VOLT` parpadea, ver arriba. Con las baterías llenas (8,2 a 8,4 V en dos celdas de litio, 6 V en 4 pilas AA) ese problema desaparece.
2. **Velocidad demasiado baja para el motor.** Los motores TT con caja de engranajes de plástico avanzan a golpes con **poca potencia** (roce estático y dientes). Prueba subiendo `drive speed` a 400–500 mm/s: si va más fluido, era eso.
3. **Velocidad máxima sin calibrar.** Con la rueda libre, ejecuta `calibrar_velocidad.py` y pon los valores con `configure maximum speed` en cada motor ([Calibrar el robot](#/calibrar)).
4. **Tiempo del control o ruido del encoder.** Para saberlo hay que medir: ejecuta el programa de diagnóstico, que registra cada vuelta del control.

@example diagnostico_control.py

El robot en el suelo con 60 cm de espacio libre. Al terminar imprime en el Shell el tiempo entre vueltas del control, la velocidad y el esfuerzo de la rueda izquierda en crucero, cuántas muestras tienen el esfuerzo casi en cero (las pausas entre ráfagas) y 30 muestras seguidas. Copia ese texto: dice si el problema está en el tiempo del control (vueltas largas), en el encoder (velocidad que salta) o en el motor (esfuerzo en cero y velocidad que oscila).

> **Nota sobre la primera versión de la comparación.** La velocidad se calculaba entre dos vueltas seguidas del control (14 ms) y se incluían las rampas de aceleración y frenado. Las dos cosas inflaban la "variación" a un 10 % en todas las configuraciones, así que no podía distinguirlas. La versión actual mide sobre ventanas de ~100 ms y solo en el crucero (el 40 % central del movimiento), y además imprime el **pico** de velocidad sobre la media. Si hiciste la comparación antes, repítela.

### Qué mostró el diagnóstico en un robot con motores TT de Yahboom

En una medición real (dos TT de Yahboom, 300 mm/s, 7,8 V):

- El tiempo entre vueltas del control era estable (14 ms, ninguna vuelta de más de 20 ms): **no es un problema de tiempo**.
- La velocidad de la rueda variaba un 13 % y el esfuerzo oscilaba entre −0,06 y 0,29 unas 4 veces por segundo. El esfuerzo **cambiaba de signo**: el control frenaba y aceleraba a golpes.
- La feedforward (esfuerzo previsto para la velocidad pedida) era de 0,55 mientras el esfuerzo real necesario rondaba 0,15. Con la velocidad máxima por defecto (1000 °/s) el control parte de un valor muy alto y la corrección lo contrarresta constantemente.

Las causas que quedan son una ganancia demasiado alta para estos motores, el juego de los engranajes de plástico (cuando el esfuerzo se invierte, el motor recorre el juego y luego "golpea") y el PWM de 50 Hz que XRPLib usa por defecto en los motores. Para compararlas en el robot:

@example probar_ganancias.py

El robot avanza 500 mm y retrocede 500 mm, alternando, con 4 configuraciones: la actual, una con ganancia menor y la integral activa en marcha, el PWM a 1 kHz y ambas a la vez. Imprime una línea por configuración con la **variación de velocidad** (cuanto menor, más fluido) y los **cambios de signo del esfuerzo** (cada uno es un frenazo). Con el resultado se elige la configuración y se ajusta con:

```python
motor.control.pid(kp=0.006, ki=0.04, kd=0.0004)
import pybricks_xrp
pybricks_xrp.INTEGRATE_MOVING = True    # la integral también actúa en marcha
pybricks_xrp.set_pwm_frequency(1000)    # PWM de 1 kHz en lugar de 50 Hz
```

## Las ruedas giran rápido cuando levanto el robot

Es **normal con `then hold`**: al terminar un movimiento, el robot intenta **mantener su posición y su rumbo**. Si lo levantas o lo giras con la mano, las ruedas giran para corregirlo, y en el aire nunca lo logran, así que siguen girando. Pybricks se comporta igual. Para evitarlo: termina el movimiento con `then coast` (las ruedas quedan sueltas), o **detén el programa con el botón del robot antes de levantarlo**. La parte integral del control está limitada para que, si el robot estuvo sujeto mucho tiempo, no arranque a fondo al soltarlo.

## No se mueve nada

- ¿Los bloques están **pegados a `program`**? Los bloques sueltos no se ejecutan ([Set up y program](#/setup)).
- ¿El XRP está encendido con la **batería** puesta? Con solo el USB los motores no reciben energía.
- ¿Tienes el `set up` con los motores en los puertos correctos (`A` izquierdo, `B` derecho)?
- ¿Pulsaste el botón del robot? El botón **detiene** el programa: no lo pulses al iniciar.

## El robot avanza hacia atrás, o gira al revés

- **Un motor al revés**: cambia `with forward` de ese motor entre `clockwise` y `counterclockwise` en `set up`.
- **La base gira a la izquierda cuando debía girar a la derecha**: el sentido de uno de los motores está mal.
- **El giroscopio sube al girar a la izquierda**: cambia `HEADING_SIGN` ([Calibrar el robot](#/calibrar)).

## El robot oscila o vibra al detenerse

Las ganancias del control son demasiado altas para tu motor. Baja `kp` a la mitad ([Calibrar el robot](#/calibrar)).

## Gira a pasos: baja la velocidad a mitad del giro y sigue

Medido en un XRP con motores TT de Yahboom, registrando cada vuelta del control por Bluetooth (`diagnostico_ciclo.py`):

- **El control iba lento.** Cada vuelta tardaba unos 19 ms en vez de 10: el cálculo ocupa 8–10 ms en el XRP y después se esperaban 10 ms completos.
- **El robot se adelantaba.** Al arrancar tarda en vencer la fricción, luego sale rápido y se pone unos 5° por delante de lo pedido. El control quita la fuerza, la velocidad cae de ~205 a ~140 °/s, y vuelve a empujar cuando lo pedido lo alcanza.

| Configuración (3 giros de 90° cada una) | Vuelta del control | Caída de velocidad a mitad del giro |
|---|---|---|
| Antes (`kd` 0,0008, espera fija de 10 ms) | ~19 ms | 33–40 % |
| Ritmo fijo (descuenta el cálculo) | ~11 ms | 27–28 % |
| Ritmo fijo y `kd` 0,0016 | ~11 ms | 17–21 % |
| Ritmo fijo y `kd` 0,0024 | ~11 ms | 15–19 %, con más cambios de signo del esfuerzo |

Desde esta versión el control va a ritmo fijo y `kd` vale 0,0016.

Además, si una vuelta del control se atrasa mucho (en una prueba, una tardó 175 ms), las trayectorias se pausan ese tiempo (`LATE_S`, 50 ms). Antes el robot seguía la trayectoria con el reloj y, después de una pausa, saltaba de golpe a donde ya debería estar: se quedaba quieto y luego se pasaba.

## Zumba parado y da un tirón hacia atrás antes de moverse

Pasa con motores de mucha fricción, como los TT de Yahboom. Al terminar un giro el robot se pasa un poco (unos 2°), y `then hold` lo intenta devolver. Con poca fuerza el motor no se mueve y **zumba**; cuando la fuerza acumulada vence la fricción, el robot **retrocede de golpe**, a veces justo antes del siguiente movimiento.

Desde esta versión, la base de tracción parada no corrige errores menores de `HOLD_TOLERANCE` grados de rueda (5 por defecto, unos 2 mm o 1,5° de giro). En la simulación, el retroceso tras cada giro bajó de unos 1,5° a unos 0,5°. El error que queda no se acumula: el siguiente movimiento parte del ángulo pedido, no del medido.

```python
import pybricks_xrp
pybricks_xrp.HOLD_TOLERANCE = 0     # corrige siempre, como antes
```

> **No probado** en el robot real cuando se escribió esto.

## Avanza menos (o más) de lo pedido

Mide el diámetro de las ruedas y corrige `wheel` en `set up` ([Calibrar el robot](#/calibrar)). El diámetro que importa es el **efectivo**: con ruedas LEGO de 62 mm y motores TT, un robot recorrió 923 mm de 1000 pedidos; con `wheel` en 56,8 mm (61,5 × 923 / 1000) recorrió los 1000. Mide con 1000 mm y corrige con esa proporción.

## Gira menos (o más) de lo pedido

Corrige `axle track`, o usa el giroscopio (`use gyro`) para que el patinaje no importe.

Aunque uses el giroscopio, `axle track` tiene que ser el **efectivo**: el robot calcula con él cómo mover las ruedas, y el giroscopio solo corrige después. Con ruedas LEGO anchas, un robot con 168 mm medidos con regla giraba con 157 mm efectivos: en cada giro de 90° los encoders contaban 6,4° menos que el giroscopio, y el giro se pasaba y volvía. `diagnostico_giros.py` muestra esa diferencia en la columna `enc-gyro`: si crece giro a giro, multiplica `axle track` por (90 − diferencia por giro) / 90.

## El programa se congela

Casi siempre hay un `time.sleep()` o un `while` sin `await`. Usa `await wait(...)`. Los bloques ya lo hacen bien; el problema aparece al escribir Python a mano ([Esperar y multitask](#/wait-multitask)).

## Un movimiento no ocurre y no hay error

Falta un `await` delante de una función `async`: la función se crea pero nunca se ejecuta. (En Python de computador aparece el aviso "coroutine ... was never awaited"; en el robot puede que no veas nada.)

## Las ramas del `multitask` se estorban

Dos ramas están moviendo el **mismo motor**. Reparte los motores: una rama, un mecanismo.

## No se detiene al pulsar el botón

- ¿Hiciste `hub.system.set_stop_button(None)`? Eso desactiva el botón.
- ¿El programa **no usa** `run_task()` ni `run_with_button()`? Sin uno de los dos no hay botón de parada.
- Usa **Stop** en el editor.

## En el editor

- **Los iconos o los botones de zoom salen vacíos**: es un problema conocido de Blockly sin acceso a internet; el fork ya los reemplaza por botones propios.
- **El panel de Python está vacío**: no hay bloques `program` o `set up`. Agrégalos.
- **No puedo borrar un bloque**: selecciónalo y pulsa **Supr**, o arrástralo a la paleta de la izquierda. La papelera de Blockly no se muestra.
