# Set up y program

Todo programa tiene dos partes, igual que en Pybricks:

1. **`set up`**: declara qué hay en el robot (motores, base, sensores) y les pone nombre.
2. **`program`**: las instrucciones, en orden, debajo del bloque.

## set up

@block pyb_setup

Dentro de `set up` se apilan los bloques de dispositivos. El nombre que les des (por ejemplo `left motor`) aparece luego en los menús de los demás bloques.

> **Ojo**: los nombres se convierten en variables de Python: `left motor` pasa a `left_motor`; las mayúsculas, acentos y espacios se limpian; y si el nombre es una palabra reservada de Python o de la librería (`motor`, `wait`, `stop`…) se le agrega un `_` al final. Usa nombres cortos y distintos entre sí.

### Motor

@block pyb_setup_motor

```python
arm = Motor(Port.C, Direction.CLOCKWISE)
```

| Opción | Significado |
|---|---|
| `on` | Puerto `A`, `B`, `C` o `D` (ver [El robot XRP](#/hardware)) |
| `with forward` | El sentido de giro que cuenta como **positivo**. Si el motor está montado al revés, usa `counterclockwise` |

### Encoder de otro motor

@block pyb_setup_encoder

```python
right_motor.set_encoder(2535, True)    # 2535 cuentas por vuelta, encoder invertido
```

Solo para motores que **no son los del XRP** (por ejemplo, un TT de Yahboom). Va en `set up`, **después** del bloque del motor al que se refiere. Los motores del XRP no lo necesitan (585 cuentas por vuelta).

| Opción | Significado |
|---|---|
| `counts/turn` | Cuentas del encoder por vuelta del eje de salida (se mide con `probar_encoder.py`; Yahboom: unas 2535 medidas, aunque la ficha da 2340) |
| `counts up` / `counts down (reversed)` | Elige `counts down` si, con potencia positiva, las cuentas **bajan** (el programa de prueba dice `REVERSA`) |

Si después de esto el robot avanza **hacia atrás**, cambia `with forward` del motor a `counterclockwise`. Más en [El robot XRP](#/hardware/otros-motores-por-ejemplo-tt-con-encoder).

### Aceleración hacia adelante y hacia atrás

@block pyb_setup_drive_accel

```python
drive_base.settings(straight_acceleration=(800, 800), reverse_acceleration=(800, 800))
```

El robot usa solo los valores que tocan según el sentido. Va en `set up`, **después** del bloque de la base. Por qué y cuándo usarlo: [Base de tracción](#/drivebase/arrancar-y-frenar-por-separado).

### Factor del giroscopio

@block pyb_setup_gyro_scale

```python
hub.imu.set_scale(0.9955)    # 1 = sin corregir
```

Corrige el giroscopio cuando el robot se queda corto (factor menor que 1) o se pasa (mayor que 1) al girar. Va en `set up`. Cómo medirlo: [Calibrar el robot](#/calibrar).

### Base de tracción

@block pyb_setup_drivebase

```python
drive_base = DriveBase(left_motor, right_motor, 60, 155)
```

| Opción | Significado |
|---|---|
| `left`, `right` | Los dos motores de las ruedas |
| `wheel` | Diámetro de la rueda en mm (XRP estándar: 60) |
| `axle track` | Distancia entre los puntos donde las ruedas tocan el suelo, en mm (XRP estándar: 155) |

En el XRP, XRPLib ya invierte el motor izquierdo, así que los dos motores de la base van en `clockwise`.

### Sensor de distancia

@block pyb_setup_distance

```python
distancia = UltrasonicSensor()
```

### Sensor de luz (línea)

@block pyb_setup_light

```python
sensor_izquierdo = LightSensor(Side.LEFT, black=14, white=87)
```

`on` elige el lado: `left` o `right` (la placa del XRP no tiene sensor central).

`black` y `white` son lo que **ese sensor** lee sobre tu negro y sobre tu blanco. Con ellos, 0 es tu línea y 100 es tu suelo en los dos sensores, aunque uno lea distinto del otro o la lona cambie. Los mides con el programa `calibrar_sensor_linea.py` ([Sensores](#/sensors/calibrar-los-sensores-de-linea)). Si dejas 0 y 100, no se corrige nada.

### Modo de ejecución

@block pyb_setup_runmode

```python
run_with_button(main)    # por defecto: el botón empieza, detiene y repite; al terminar solo, sale
run_task(main())         # "once, when RUN is pressed": corre una vez al pulsar RUN
```

Sin este bloque, el programa se ejecuta **con el botón** del XRP. Elige `once, when RUN is pressed` si quieres que el programa corra una sola vez al pulsar **RUN** en el editor, y que el botón solo lo detenga.

### Cronómetro

@block pyb_setup_watch

```python
reloj = StopWatch()
```

## program

@block pyb_program

Marca dónde empiezan las instrucciones. En el Python generado todo lo que cuelga de este bloque queda dentro de `async def main():`, y al final se agrega `run_with_button(main)`: el programa **espera el botón del XRP** (ver [Empezar con el botón](#/hub/empezar-detener-y-repetir-con-el-boton)).

El robot (`hub = XRPHub()`) se crea solo; no hay bloque para eso.

## Bloques sueltos

Los bloques que no cuelgan de `program` ni de una tarea propia **no se ejecutan**. Si no ves el robot moverse, revisa que estén pegados.

## Programas sin `set up`

Si el espacio de trabajo no tiene ni `set up` ni `program`, el editor genera el Python de los bloques sueltos como lo hacía XRPCode antes (modo compatible con los bloques originales del XRP).
