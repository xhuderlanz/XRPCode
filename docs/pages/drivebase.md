# Base de tracción

La base de tracción (`DriveBase`) mueve las dos ruedas a la vez para avanzar en recta, girar o hacer curvas. La [declaras en `set up`](#/setup) con el diámetro de la rueda y la separación entre ruedas.

## Convenciones

- **Distancias** en milímetros (mm); **ángulos** en grados (°).
- **Giro positivo = a la derecha** (sentido horario visto desde arriba), como en Pybricks.
- Las velocidades están en mm/s y °/s.

## Moverse una distancia o un ángulo

Estos bloques hacen una **maniobra**: aceleran, siguen a velocidad constante y frenan. Con el modo de menú eliges el tipo de maniobra:

### straight

@block pyb_drive_move straight

```python
await drive_base.straight(250, then=Stop.HOLD)
```

Avanza `distance` mm. Una distancia negativa va marcha atrás.

### turn by / turn to

@block pyb_drive_move turn

@block pyb_drive_move turn_to

```python
await drive_base.turn(90, then=Stop.HOLD)                 # girar 90° desde donde está
await drive_base.turn(90, then=Stop.HOLD, absolute=True)  # girar HASTA apuntar a 90°
```

`turn by` gira ese ángulo desde la posición actual. `turn to` gira hasta un **rumbo absoluto**: 0° es hacia donde apuntaba el robot cuando empezó el programa (o desde el último `reset`).

### curve (arco)

@block pyb_drive_move arc_deg

@block pyb_drive_move arc_mm

```python
await drive_base.arc(100, angle=90)       # curva de radio 100 mm que gira 90°
await drive_base.arc(100, distance=250)   # curva de radio 100 mm que recorre 250 mm
```

Un **radio positivo** da una curva hacia la derecha; **negativo**, hacia la izquierda. Un ángulo o una distancia negativos van hacia atrás. Hay que dar el ángulo **o** la distancia, no los dos.

### then: qué pasa al terminar

| Opción | Python | Efecto |
|---|---|---|
| `hold` | `Stop.HOLD` | El robot se queda sujeto en su posición (los motores resisten). Es lo normal. |
| `brake` | `Stop.BRAKE` | Frena y queda con los motores en corto. |
| `coast` | `Stop.COAST` | Los motores quedan sueltos. |
| `continue` | `Stop.NONE` | **No frena**: la siguiente maniobra empieza a la velocidad que traía. Sirve para encadenar rectas sin pararse. |

### Movimientos seguidos, sin pausas

Al acabar una recta con `hold`, el programa pasa al movimiento siguiente en cuanto las ruedas están casi en su sitio (menos de 5°, unos 3 mm). Un giro sí termina de ajustarse antes de seguir, para no perder rumbo, pero tarda muy poco. No hay que poner nada. El error no se acumula, porque cada movimiento parte del punto donde debía acabar el anterior. Si no viene otro movimiento, el robot termina de ajustarse solo.

Entre una recta y un giro el robot sí baja a velocidad cero: tiene que hacerlo para girar en su sitio. Para unir recta y giro sin parar, usa una curva (`arc`) o `then=Stop.NONE` entre tramos que van en la misma dirección.

### wait: terminar o seguir

Los bloques de maniobra esperan a que el movimiento termine (`await`). En Python puedes pasar `wait=False` para que el programa siga mientras el robot se mueve; en bloques, usa [multitask](#/wait-multitask).

```python
await drive_base.straight(400, wait=False)   # sigue de inmediato
# ... otras cosas ...
while not drive_base.done():
    await wait(10)
```

## Mover sin parar

### start at … and …

@block pyb_drive_start

```python
drive_base.drive(100, 0)    # 100 mm/s en recta, sin girar
```

Empieza a avanzar con una **velocidad** (mm/s) y una **velocidad de giro** (°/s), y **sigue** hasta que lo detengas. Es la base de un seguidor de línea. Observa que no lleva `await`.

### stop

@block pyb_drive_stop

```python
drive_base.stop()    # coast: ruedas sueltas
drive_base.brake()
drive_base.hold()
```

Detiene la base: `coast` deja las ruedas sueltas, `brake` las frena y `hold` las mantiene en su sitio.

### follow line

@block pyb_follow_line

```python
await drive_base.follow_line(sensor_izquierdo, sensor_derecho, 300, speed=100, gain=0.8, then=Stop.HOLD)
```

Sigue una línea negra hasta recorrer la distancia. Los dos sensores van **uno a cada lado de la línea**, y el robot gira lo necesario para que los dos lean igual. Primero [calibra los sensores](#/sensors/calibrar-los-sensores-de-linea).

- `gain` es cuántos grados por segundo gira por cada punto de diferencia entre los dos sensores. Si el robot **se mueve en zigzag**, baja `gain` o la velocidad. Si **se sale en las curvas**, sube `gain`.
- Frena a tiempo para quedar en la distancia pedida, y `then` funciona como en `straight`.
- Una línea de unos 20 mm de ancho con los sensores a 20 mm de su centro es una buena medida de partida.

## Giroscopio

@block pyb_drive_use_gyro

```python
drive_base.use_gyro(True)
```

Con `gyro`, los giros y las rectas usan el giroscopio del robot además de los encoders, y se corrigen el patinaje de las ruedas y la deriva. Con `no gyro` solo se usan los encoders.

> **Cuidado**: el ángulo del giroscopio se calcula sumando lecturas, así que puede derivar poco a poco, sobre todo en programas largos. Deja el robot quieto al iniciar el programa. Además, el sentido del ángulo (si sube al girar a la derecha) hay que comprobarlo en tu robot: ver [Calibrar el robot](#/calibrar).

## Medir

@block pyb_drive_measure

```python
drive_base.distance()    # mm
drive_base.angle()       # grados
drive_base.state()       # (distancia, velocidad, ángulo, velocidad de giro)
drive_base.done()        # True cuando terminó la maniobra
drive_base.stalled()     # True si alguna rueda está bloqueada
```

El menú `get` también da `speed` y `turn rate` (se leen de `state()`).

### reset

@block pyb_drive_reset

```python
drive_base.reset(0, 0)
```

Pone la distancia y el ángulo en los valores dados. **También detiene la base**, como en Pybricks 3.6.

## Configurar velocidad y aceleración

@block pyb_drive_configure straight_speed

@block pyb_drive_configure turn_rate

```python
drive_base.settings(straight_speed=200, straight_acceleration=750, turn_rate=150, turn_acceleration=750)
```

| Opción del bloque | Parámetro | Valor por defecto |
|---|---|---|
| `drive speed` | `straight_speed` | 200 mm/s |
| `drive acceleration` | `straight_acceleration` | 750 mm/s² |
| `drive start + brake` | `straight_acceleration=(arrancar, frenar)` | 750 y 750 mm/s² |
| `turn speed` | `turn_rate` | 150 °/s |
| `turn acceleration` | `turn_acceleration` | 750 °/s² |
| `turn start + brake` | `turn_acceleration=(arrancar, frenar)` | 750 y 750 °/s² |

Sin parámetros devuelve los cuatro valores. La velocidad real nunca pasa de la velocidad máxima de los motores ([Motores](#/motors)).

### Arrancar y frenar por separado

Se configura **una sola vez en `set up`**, con valores para ir hacia adelante y hacia atrás. Después el programa usa los bloques de mover normales y el robot elige solo los que tocan.

@block pyb_setup_drive_accel

```python
drive_base.settings(straight_acceleration=(800, 800), reverse_acceleration=(800, 800))
await drive_base.straight(250)     # arranca a 800 y frena a 800 mm/s²
await drive_base.straight(-250)    # arranca a 800 y frena a 800 mm/s²
```

Cada pareja es `(arrancar, frenar)`. Un solo número pone la misma aceleración para las dos.

**Empieza con los cuatro valores iguales.** Así el robot llega a su velocidad máxima justo en la mitad del recorrido y se mueve suave en los dos sentidos. Con 800 en todo, un recorrido de 9 movimientos repetido 10 veces terminó a menos de 4 mm del inicio, adelante y a los lados (medido con regla).

> **Limpia las ruedas antes de calibrar y antes de cada ronda.** En ese mismo recorrido, con los mismos valores y las ruedas sin limpiar, el robot terminaba 15 a 20 mm a un lado. El polvo quita agarre y el robot resbala al frenar. Limpia también la rueda loca.

Sirve cuando el robot tiene menos agarre en un sentido. Si la rueda loca y el peso están **delante** de las ruedas motrices, al **frenar hacia adelante** y al **arrancar hacia atrás** el peso se va a la rueda loca y las ruedas motrices agarran menos. Suaviza primero esos dos momentos, y mide los demás antes de subirlos: frenar fuerte también hace resbalar.

Medido en un robot con motores de Yahboom (batería y rueda loca delante), con el sensor de distancia, en rectas de 250 mm de ida y vuelta. En cada caso, el resto del recorrido iba muy suave (300 mm/s²):

| Qué se probó | Corrimiento por repetición |
|---|---|
| Ida `(1750, 800)` | 0,6 mm |
| Vuelta `(800, 1750)` en un tramo | 2,9 mm |
| Vuelta `(800, 1750)` en dos tramos (150 + 100) | **9,2 mm** |
| Vuelta `(800, 800)` en dos tramos | **0,2 mm** |

Una ida y vuelta del mismo largo puede engañar, porque los errores de los dos sentidos se compensan. Prueba también con la vuelta partida en dos tramos. Más en [Calibrar](#/calibrar).

> **Ojo**: si en `program` usas `configure drive acceleration` o `drive start + brake`, ese valor reemplaza al de `set up` **en los dos sentidos** desde ese momento.

## Solo en Python

```python
await drive_base.move_by(300, 100)    # ir a (dx, dy) mm: gira hacia allá y avanza en línea recta
```

Se mide en el área de juego: el eje X es hacia donde apuntaba el robot al iniciar y el eje Y está 90° a la izquierda.

## Ejemplo: un cuadrado

@example cuadrado.py
