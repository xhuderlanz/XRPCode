# Hub: luz, sonido y botón

En Pybricks el "hub" es el cerebro del robot. En el XRP es la placa del robot, y la librería la llama `hub` (`hub = XRPHub()`, se crea sola). Estos bloques usan el LED, el zumbador y el botón de la placa.

## Luz

@block pyb_hub_light

```python
hub.light.on(Color.GREEN)
hub.light.off()
```

Colores: `red`, `orange`, `yellow`, `green`, `cyan`, `blue`, `violet`, `magenta`, `white` y `none` (apagado). La librería intenta poner el color en el LED RGB de la placa; si no se puede, enciende el LED normal con cualquier color distinto de `none`. Esto no se ha probado en un XRP real.

## Sonido

@block pyb_hub_beep

```python
await hub.speaker.beep(500, 100)    # 500 Hz durante 100 ms
```

El pitido **espera** a terminar (como `wait`). Usa el zumbador de la placa del XRP.

## Botón de parada

@block pyb_hub_stop_button

```python
hub.system.set_stop_button(Button.CENTER)   # el botón del XRP detiene el programa (por defecto)
hub.system.set_stop_button(None)            # el botón no detiene el programa
```

Con `none` el botón **deja de detener el programa**. Úsalo solo si tu programa necesita ese botón para otra cosa; recuerda que entonces solo podrás detenerlo con **Stop** en el editor.

## Empezar, detener y repetir con el botón

El XRP tiene un solo botón de usuario. **Por defecto lo usan todos los programas de bloques**:

1. Pulsas **RUN** en el editor (o enciendes el robot, si ya guardaste el programa) y el robot **espera**. El LED de la placa queda encendido.
2. **Pulsa el botón** del robot: el programa empieza.
3. **Púlsalo otra vez**: el programa se detiene y los motores quedan sueltos.
4. **Púlsalo de nuevo**: el programa se ejecuta otra vez desde el principio.
5. Cuando el programa **termina solo**, también termina `run_with_button` y el editor vuelve a mostrar **RUN**.

```python
run_with_button(main)
```

Cada ejecución empieza con la distancia y el ángulo de la base de tracción en 0 y el rumbo del giroscopio en 0. Los ángulos de los motores y las variables globales **no** se reinician. Si el programa da un error, se imprime en el Shell y el programa termina. El bloque `stop program` termina todo.

Si prefieres que, al terminar solo, vuelva a esperar el botón para repetirlo (por ejemplo en la pista, sin tocar la computadora), usa `run_with_button(main, repeat=True)`.

Para volver al modo de una sola ejecución (el programa corre al pulsar **RUN** y el botón solo lo detiene), agrega en `set up` el bloque `run program` ([Set up y program](#/setup/modo-de-ejecucion)).

### Esperar el botón dentro del programa

Si necesitas esperar una pulsación en medio del programa, usa este bloque:

@block pyb_hub_wait_button

```python
await hub.buttons.wait_for_press()
```

Espera a que se **pulse y se suelte** el botón del robot, y entonces el programa sigue. Con el modo por defecto ya no hace falta para empezar, pero sirve para pausar en un punto. Con `run_task` (modo `once`), pon este bloque al principio de `program` para que el robot espere el botón:

@example iniciar_con_boton.py

- **Mientras el programa espera el botón, ese botón no lo detiene.** En cuanto sigue, el botón vuelve a servir para detener.
- Si el botón ya estaba pulsado cuando llega a este bloque, espera a que lo suelten y a una pulsación nueva.
- **No uses `wait until` con `button is pressed` para empezar**: esa misma pulsación también detendría el programa. Usa este bloque.

> **No probado**: se probó en simulación. Para arrancar sin cable, XRPCode deja el robot configurado para ejecutar el último programa que corriste con RUN cuando lo enciendes (según el código del editor); no se ha comprobado en este robot. Los reglamentos de las competencias, como WRO, piden su propio botón de inicio y parada: revisa el del año.

## Detener el programa

@block pyb_stop_program

```python
raise SystemExit
```

Termina el programa en ese punto y detiene los motores.

## Imprimir y comentar

@block pyb_print

@block pyb_comment

```python
print("Hello, Pybricks!")
# Describe your program.
```

`print` escribe en el panel **Shell** del editor. El comentario no hace nada: sirve para explicar el programa.

## Solo en Python

```python
hub.battery.voltage()    # voltaje de la batería en mV
```
