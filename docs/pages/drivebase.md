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
| `turn speed` | `turn_rate` | 150 °/s |
| `turn acceleration` | `turn_acceleration` | 750 °/s² |

Sin parámetros devuelve los cuatro valores. La velocidad real nunca pasa de la velocidad máxima de los motores ([Motores](#/motors)).

## Solo en Python

```python
await drive_base.move_by(300, 100)    # ir a (dx, dy) mm: gira hacia allá y avanza en línea recta
```

Se mide en el área de juego: el eje X es hacia donde apuntaba el robot al iniciar y el eje Y está 90° a la izquierda.

## Ejemplo: un cuadrado

@example cuadrado.py
