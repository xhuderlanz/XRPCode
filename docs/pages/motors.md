# Motores

Los motores de **mecanismos** (brazo, pinza, rodillo) se usan con los bloques de esta página. Se declaran en [`set up`](#/setup) con su puerto (`A` a `D`).

Todos los motores usan **grados** (°) como unidad: ángulos en °, velocidades en °/s. Los encoders del XRP miden la posición, así que el motor puede ir a un ángulo exacto y mantenerlo.

## Mover el motor

El bloque `run at … ` cambia de forma según el menú. Todos usan una **velocidad** en °/s; con velocidad **negativa** el motor gira al revés.

### by (un ángulo)

@block pyb_motor_run angle

```python
await arm.run_angle(500, 360, then=Stop.HOLD)
```

Gira ese ángulo **desde donde está** y se detiene. Con `360` da una vuelta.

### towards (hasta un ángulo)

@block pyb_motor_run target

```python
await arm.run_target(500, 90, then=Stop.HOLD)
```

Va **hasta** el ángulo absoluto dado (tomando como 0 el último `reset angle`). La dirección se elige sola según dónde esté el motor, y la velocidad se toma siempre positiva. No da vueltas "por el otro lado": de 350° a 10° retrocede 340°.

### forever (sin parar)

@block pyb_motor_run forever

```python
arm.run(500)     # sin await: sigue girando
```

Empieza a girar a esa velocidad y **el programa sigue**. Hay que detenerlo con `stop`.

### for (un tiempo)

@block pyb_motor_run time

```python
await arm.run_time(500, 1000, then=Stop.HOLD)   # 1000 ms
```

### to end stop (hasta el tope)

@block pyb_motor_run stalled

```python
angulo = await arm.run_until_stalled(200, then=Stop.COAST, duty_limit=50)
```

Gira hasta que el motor **se bloquea** (choca con un tope o una pieza) y entonces se detiene. Devuelve el ángulo donde se atascó. `with power limit` baja la potencia máxima (en %) para no forzar el mecanismo. Es la forma de **buscar el cero** de un brazo: sube hasta el tope y haz `reset angle`.

### then

Igual que en la [base de tracción](#/drivebase): `hold` sujeta el motor en su posición, `brake` lo frena, `coast` lo deja suelto y `continue` no lo frena.

## Detener

@block pyb_motor_stop

```python
arm.hold()     # sujetar
arm.brake()    # frenar
arm.stop()     # soltar (coast)
```

## Potencia directa (sin control)

@block pyb_motor_dc

```python
arm.dc(50)     # 50 % de potencia, sin encoder ni control de velocidad
```

## Medir

@block pyb_motor_reset_angle

@block pyb_motor_measure

```python
arm.angle()        # ángulo actual (°)
arm.speed()        # velocidad (°/s)
arm.load()         # esfuerzo que está haciendo el motor (% de la potencia)
arm.stalled()      # True si está bloqueado
arm.done()         # True cuando terminó la maniobra
arm.reset_angle(0)
```

> **Ojo**: `load()` no es el par en mNm de Pybricks: es el **porcentaje de potencia** que el control le está dando al motor. Sirve para detectar esfuerzo, no para medir fuerza.

## Configurar límites

@block pyb_motor_configure speed

```python
arm.control.limits(speed=800, acceleration=2000, torque=60)
```

| Opción del bloque | Parámetro | Por defecto |
|---|---|---|
| `maximum speed` | `speed` (°/s) | 1000 |
| `acceleration` | `acceleration` (°/s²) | 2000 |
| `maximum power` | `torque` (% de potencia) | 100 |

> **Importante**: el **1000 °/s es una estimación**, no una medida de tu motor. Si es mayor que la velocidad real, los movimientos no alcanzan la velocidad pedida y el control pierde precisión. Mídelo con `await motor.calibrate()` (ver [Calibrar el robot](#/calibrar)).

## Solo en Python

```python
arm = Motor(Port.C, Direction.CLOCKWISE, gears=[12, 36])   # engranajes: 12 dientes mueven uno de 36
arm.control.pid(kp=0.012, ki=0.04, kd=0.0008)              # ganancias del control
arm.control.target_tolerances(speed=50, position=3)        # cuándo se considera "llegó"
arm.control.stall_tolerances(speed=20, time=200)           # cuándo se considera "atascado"
await arm.calibrate()                                       # mide la velocidad máxima (levanta el robot)
arm.track_target(90)                                        # sigue un ángulo continuamente
```

`gears` acepta una lista de dos números (`[impulsor, impulsado]`) o una lista de pares para varias etapas, y hace que `angle()` y las velocidades se midan en el **eje de salida**.

## Ejemplo: brazo y pinza

@example tareas_con_carrera.py
