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
- ¿El programa **no usa** `run_task()`? Sin `run_task` no hay botón de parada.
- Usa **Stop** en el editor.

## En el editor

- **Los iconos o los botones de zoom salen vacíos**: es un problema conocido de Blockly sin acceso a internet; el fork ya los reemplaza por botones propios.
- **El panel de Python está vacío**: no hay bloques `program` o `set up`. Agrégalos.
- **No puedo borrar un bloque**: selecciónalo y pulsa **Supr**, o arrástralo a la paleta de la izquierda. La papelera de Blockly no se muestra.
