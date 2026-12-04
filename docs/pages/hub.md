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
