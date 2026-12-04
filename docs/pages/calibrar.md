# Calibrar el robot

> **Poco probado**: la librería se desarrolló en simulación y en un XRP real solo se ha comprobado que el robot se mueve. Los valores por defecto (velocidad máxima, ganancias del control, sentido del giroscopio) son **estimaciones**. Hay que calibrarlos en tu robot antes de fiarte de él. Esta página es el orden recomendado.

## 1. El sentido del giroscopio

Sube este programa al robot y ejecútalo:

@example probar_giroscopio.py

Mientras imprime, **gira el robot a mano hacia la derecha**. El rumbo debe **subir**. Si baja, cambia el signo al principio de tu programa:

```python
import pybricks_xrp
pybricks_xrp.HEADING_SIGN = 1     # por defecto es -1
```

(También puedes editar `HEADING_SIGN` dentro de `pybricks_xrp.py`.) Gira el robot una vuelta completa a mano: el rumbo debe quedar cerca de 360. Si es muy distinto, calibra el giroscopio con XRPLib (`IMU.get_default_imu().calibrate()`, con el robot quieto) y vuelve a probar.

## 2. Medir las ruedas y el eje

Los 60 mm y 155 mm son los valores estándar del XRP. Compruébalos con tu robot:

**Diámetro de la rueda.** Haz `straight(1000)` y mide con una regla cuánto avanzó de verdad:

```text
diámetro nuevo = diámetro actual × (distancia medida ÷ 1000)
```

Ejemplo: avanzó 950 mm → `60 × 0,95 = 57 mm`.

**Distancia entre ruedas (axle track).** Haz `turn(360)` (sin giroscopio: `use gyro` en `no gyro`) y mira cuánto giró de verdad:

```text
axle track nuevo = axle track actual × (360 ÷ giro real)
```

Ejemplo: giró 370° → `155 × 360 ÷ 370 ≈ 151 mm`. Si gira de menos, el eje real es más largo de lo declarado.

Repite hasta que coincidan. Ajusta en el bloque `drive base` de `set up`.

## 3. La velocidad máxima de cada motor

El control necesita saber la velocidad máxima real de cada motor. El valor por defecto (1000 °/s) es una **estimación**. **Levanta el robot** (las ruedas giran en el aire a toda potencia) y ejecuta:

@example calibrar_velocidad.py

`calibrate()` mide la velocidad a potencia 100 % y deja `max_speed` en el **90 %** de ese valor, para que el control tenga margen. Si el motor casi no gira (menos de 100 °/s: desconectado o bloqueado), **no cambia** `max_speed` y devuelve ese valor bajo: revisa el cable. Anota los valores y ponlos al inicio de tu programa con el bloque `configure maximum speed` o en Python con `motor.control.limits(speed=...)`.

## 4. Afinar el control (ganancias)

Las ganancias que trae son un punto de partida:

| Ganancia | Valor inicial | Qué hace |
|---|---|---|
| `kp` | 0,012 | Corrige el error de posición |
| `ki` | 0,04 | Corrige el error que queda parado (por la fricción) |
| `kd` | 0,0008 | Frena para no pasarse |

Pasos para un motor de mecanismo:

1. Mueve el brazo `run_target(300, 90)` varias veces y mira si **se pasa y oscila** o **se queda corto**.
2. Si oscila: baja `kp` (por ejemplo a la mitad) o sube `kd`.
3. Si se queda corto o tarda en llegar: sube `kp` un poco o sube `ki`.
4. Cambia de a una ganancia a la vez, con `motor.control.pid(kp=..., ki=..., kd=...)`.

La base de tracción usa las mismas ganancias de los dos motores de las ruedas.

## 5. Pruebas de aceptación

Para saber si el robot sirve (o para comparar con tus SPIKE gastados), mide siempre lo mismo:

| Prueba | Cómo | Qué mirar |
|---|---|---|
| Repetición | [Ida y vuelta ×10](#/calibrar/prueba-de-ida-y-vuelta) | Cuánto se corrió el robot del punto de partida |
| Recta | `straight(1000)` 5 veces, desde el mismo punto | Dispersión de la posición final |
| Cuadrado | 4 × (`straight(300)` + `turn(90)`) | Distancia entre el punto de partida y el final |
| Brazo | `run_target(300, 90)` y `run_target(300, 0)` ×10 | Si vuelve al mismo ángulo (`angle()`) |

Anota los números de cada prueba **con el mismo robot, la misma superficie y la misma batería**, y compáralos con los de tus SPIKE.

## Prueba de ida y vuelta

@example repetir_ida_y_vuelta.py

## 6. Batería

Con la batería baja los motores pierden fuerza y el robot avanza menos. Calibra y compite con la batería cargada, y vuelve a probar la recta si la cambias.
