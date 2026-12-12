# Sensores

Los sensores se declaran en [`set up`](#/setup) (menos el giroscopio y el botón, que son del propio robot). Después sus bloques de lectura se usan donde hace falta un número o un sí/no.

## Distancia

@block pyb_distance

```python
distancia.distance()    # milímetros
```

Usa el sensor de ultrasonido del XRP. Si no ve nada, devuelve el máximo de XRPLib; no lo uses como medida exacta cerca del límite del sensor.

## Luz reflejada (línea)

@block pyb_reflection

```python
sensor_izquierdo.reflection()    # 0 = negro ... 100 = blanco
```

Mide cuánta luz vuelve del suelo. La escala es la de Pybricks: **100 es blanco y 0 es negro** (XRPLib da lo contrario; la librería lo invierte).

Con dos sensores, la diferencia entre el izquierdo y el derecho sirve para seguir una línea ([ejemplo abajo](#/sensors/ejemplo-seguidor-de-linea)), o puedes usar el bloque [`follow line`](#/drivebase/follow-line) que lo hace por ti.

La placa del XRP tiene **dos** sensores de línea, uno a cada lado (no hay central).

### Calibrar los sensores de línea

Cada sensor lee distinto, y cada lona también. Sin calibrar, un 50 en el sensor izquierdo puede ser el borde de la línea y en el derecho puede ser blanco puro, y el robot se desvía hacia un lado.

El programa `calibrar_sensor_linea.py` (en los ejemplos) mide, **con el robot quieto**, lo que lee cada sensor sobre tu blanco y sobre tu negro. También **averigua cuál es el de tu izquierda y cuál el de tu derecha**: tú tapas con negro el de tu izquierda (mirando el robot desde atrás, hacia donde avanza) y el programa ve cuál sensor de XRPLib bajó. Si en tu montaje XRPLib llama `RIGHT` al de tu izquierda, te lo avisa y te da los lados ya cambiados. Al final te da `black`, `white` y el lado (`on`) para cada uno, que pones en el bloque `light sensor` de [`set up`](#/setup/sensor-de-luz-linea), y te deja ver las lecturas ya corregidas.

Hazlo en el mismo suelo y con la misma luz donde vas a competir.

@example calibrar_sensor_linea.py

## Giroscopio: rumbo

@block pyb_hub_heading

@block pyb_hub_reset_heading

```python
hub.imu.heading()          # grados; sube al girar a la derecha
hub.imu.reset_heading(0)
```

El rumbo es **continuo**: pasar de 359° a 360° no vuelve a 0. Es independiente del ángulo de la [base de tracción](#/drivebase), que tiene su propio `reset`.

> **No probado**: el sentido del giroscopio (`HEADING_SIGN` en la librería) hay que comprobarlo en tu robot. Si el rumbo baja cuando giras a la derecha, ver [Calibrar el robot](#/calibrar).

## Botón del robot

@block pyb_hub_button

```python
Button.CENTER in hub.buttons.pressed()
```

Es `true` mientras el botón del XRP está pulsado. Recuerda que **ese mismo botón detiene el programa** ([El robot XRP](#/hardware)). Para esperar una pulsación, usa mejor el bloque `wait for button press` ([Hub](#/hub/esperar-el-boton-dentro-del-programa)), que no detiene el programa.

## Cronómetro

@block pyb_watch_time

@block pyb_watch_do

```python
reloj.time()      # milisegundos desde que se creó o se reinició
reloj.pause()
reloj.resume()
reloj.reset()
```

## Ejemplo: seguidor de línea

@example seguir_linea.py

## Ejemplo: seguir una línea una distancia

@example seguir_linea_distancia.py

## Ejemplo: avanzar hasta un obstáculo

@example hasta_obstaculo.py

## Ejemplo: giroscopio y cronómetro

@example gyro_y_cronometro.py
