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

## Avanza menos (o más) de lo pedido

Mide el diámetro de las ruedas y corrige `wheel` en `set up` ([Calibrar el robot](#/calibrar)).

## Gira menos (o más) de lo pedido

Corrige `axle track`, o usa el giroscopio (`use gyro`) para que el patinaje no importe.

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
