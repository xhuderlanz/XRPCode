# Calibrar el robot

Cada robot es distinto: cambian el motor, la rueda, el peso y hasta el giroscopio. Este programa encuentra los valores **de tu robot** paso a paso, con cualquier robot que use esta placa y tenga dos ruedas con encoder en los puertos A y B.

> **Estado:** el método es el que se usó a mano en un robot real. El programa se probó completo en simulación, con tres robots de medidas conocidas, y encontró los valores correctos. **Todavía no se ha hecho una calibración completa con él en un robot real.**

## Calibración paso a paso

**Antes de empezar:**

1. **Limpia las ruedas y la rueda loca.** Sucias, el robot resbala y todo sale mal ([cuánto cambia](#/precision/7-las-ruedas-sucias)).
2. Carga la batería.
3. Sube la versión actual de `pybricks_xrp.py` a `/lib` ([Instalación](#/instalar)).
4. Ten a mano una regla, cinta, un marcador y una caja donde apoyar el robot con las ruedas en el aire.
5. Usa la **misma superficie** en la que va a trabajar el robot.

Abre el programa en el editor, pulsa **RUN** y contesta en el Shell: escribe el número y pulsa Enter. Enter solo acepta el valor entre corchetes. Los decimales pueden ir con punto o con coma.

| Dato que pide | De dónde sale |
|---|---|
| Cuentas por vuelta de fábrica | Pulsos del encoder × 4 × reducción. Motor del XRP: 585. TT de Yahboom: 13 × 4 × 45 = 2340. Si no lo sabes, deja 585 |
| Diámetro de la rueda | Regla |
| Grosor de la rueda | Regla. Sirve para avisar si la separación calculada no tiene sentido |
| Distancia entre ruedas | Regla, de centro a centro |
| Espacio libre | Desde el frente del robot hasta el primer obstáculo, mirando también a los lados; el más pequeño. Con 1150 mm o más, la recta de la etapa 2 mide 1000 mm y el diámetro sale más exacto |

### Etapa 1: encoder (robot levantado)

Comprueba hacia dónde gira cada motor y hacia dónde cuenta su encoder. Después gira cada rueda 10 vueltas, **despacio y con pitidos** (3 para empezar, uno largo al terminar). **Tú cuentas en voz alta cuántas veces pasa la marca por arriba**; es el único dato que no puede medir el robot. Antes dejas la marca arriba a mano, y al final la llevas arriba otra vez por el camino más corto: si la llevas hacia adelante, suma 1 a tu cuenta. Si no pudiste contar, responde 0 y se repite. La primera vez son solo 3 vueltas, por si el dato de fábrica está muy lejos. Al final mide la velocidad máxima: las ruedas giran a toda potencia.

**Resultado:** cuentas reales, sentido y velocidad máxima.

### Etapa 2: adelante y atrás

1. Un giro pequeño, para comprobar el sentido del giroscopio.
2. Una recta larga y lenta. Mides con la regla y el programa corrige el diámetro de la rueda. La repite hasta que el error sea de 2 mm o menos.
3. Ida y vuelta, 10 veces, de dos formas: avanzando en un tramo y volviendo en dos, y al revés. Así calcula por separado cuánto se pasa al avanzar y al retroceder. Si resbala, baja la aceleración (800, 600, 450, 300) y vuelve a probar.

**Resultado:** diámetro real y aceleración.

### Etapa 3: giros

Cinco vueltas a la derecha y cinco a la izquierda, en el sitio. Después de cada una **alineas el robot a mano con la cinta, sin levantarlo**, y el programa compara lo que marca el giroscopio con las vueltas exactas. No hace falta transportador.

**Resultado:** factor del giroscopio y separación real entre ruedas. Es normal que sea distinta de la de la regla.

### Etapa 4: cuadrados

Cinco cuadrados a la derecha y cinco a la izquierda. Aquí no se ajusta nada: es la comprobación. Mides cuánto quedó del inicio y el programa dice si está muy bien, aceptable o si hay que repetir.

### Al terminar

Imprime el programa con tus valores, listo para copiar. Si usas bloques, pon esos mismos números en `set up`.

**Se puede hacer en varios días.** Cada etapa terminada se guarda en el robot, en `/calibracion.json`. Para parar, pulsa el botón del robot mientras se mueve. Al volver a pulsar RUN, pregunta desde qué etapa quieres seguir.

**Vuelve a calibrar** si cambias motores, ruedas o el reparto del peso. Si el robot empieza a fallar sin haber cambiado nada, limpia las ruedas antes de calibrar.

@example calibrar_robot.py

## Calibrar a mano

Lo que sigue es cada ajuste por separado, por si quieres revisar solo uno o entender de dónde sale.

### El sentido del giroscopio

Sube este programa al robot y ejecútalo:

@example probar_giroscopio.py

Mientras imprime, **gira el robot a mano hacia la derecha**. El rumbo debe **subir**. Si baja, cambia el signo al principio de tu programa:

```python
import pybricks_xrp
pybricks_xrp.HEADING_SIGN = 1     # por defecto es -1
```

(También puedes editar `HEADING_SIGN` dentro de `pybricks_xrp.py`.) Gira el robot una vuelta completa a mano: el rumbo debe quedar cerca de 360. Si es muy distinto, calibra el giroscopio con XRPLib (`IMU.get_default_imu().calibrate()`, con el robot quieto) y vuelve a probar.

### Medir las ruedas y el eje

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

### La velocidad máxima de cada motor

El control necesita saber la velocidad máxima real de cada motor. El valor por defecto (1000 °/s) es una **estimación**. **Levanta el robot** (las ruedas giran en el aire a toda potencia) y ejecuta:

@example calibrar_velocidad.py

`calibrate()` mide la velocidad a potencia 100 % y deja `max_speed` en el **90 %** de ese valor, para que el control tenga margen. Si el motor casi no gira (menos de 100 °/s: desconectado o bloqueado), **no cambia** `max_speed` y devuelve ese valor bajo: revisa el cable. Anota los valores y ponlos al inicio de tu programa con el bloque `configure maximum speed` o en Python con `motor.control.limits(speed=...)`.

### Afinar el control (ganancias)

Las ganancias que trae son un punto de partida:

| Ganancia | Valor inicial | Qué hace |
|---|---|---|
| `kp` | 0,012 | Corrige el error de posición |
| `ki` | 0,04 | Corrige el error que queda parado (por la fricción) |
| `kd` | 0,0016 | Frena para no pasarse |

Pasos para un motor de mecanismo:

1. Mueve el brazo `run_target(300, 90)` varias veces y mira si **se pasa y oscila** o **se queda corto**.
2. Si oscila: baja `kp` (por ejemplo a la mitad) o sube `kd`.
3. Si se queda corto o tarda en llegar: sube `kp` un poco o sube `ki`.
4. Cambia de a una ganancia a la vez, con `motor.control.pid(kp=..., ki=..., kd=...)`.

La base de tracción usa las mismas ganancias de los dos motores de las ruedas.

### Pruebas de aceptación

Para saber si el robot sirve (o para comparar con tus SPIKE gastados), mide siempre lo mismo:

| Prueba | Cómo | Qué mirar |
|---|---|---|
| Repetición | [Ida y vuelta ×10](#/calibrar/prueba-de-ida-y-vuelta) | Cuánto se corrió el robot del punto de partida |
| Recta | `straight(1000)` 5 veces, desde el mismo punto | Dispersión de la posición final |
| Cuadrado | 4 × (`straight(300)` + `turn(90)`) | Distancia entre el punto de partida y el final |
| Brazo | `run_target(300, 90)` y `run_target(300, 0)` ×10 | Si vuelve al mismo ángulo (`angle()`) |

Anota los números de cada prueba **con el mismo robot, la misma superficie y la misma batería**, y compáralos con los de tus SPIKE.

## El cuadrado no cierra (no vuelve al punto de partida)

Un cuadrado repetido varias veces acumula los errores. Estas pruebas separan la causa. Hazlas en orden, **con la misma superficie y batería**.

> **Un cálculo para tener la medida**: si el giroscopio tiene un error de escala de **1 %**, cada giro de "90°" es de 90,9°, y un cuadrado de 25 cm repetido 4 veces (16 giros) termina a unos **4 cm** del punto de partida. Con 2 % son unos 9 cm. Es un cálculo geométrico, no una medida de tu robot.

### 1. Limpia las ruedas y baja la aceleración

Lo que hace resbalar a las ruedas es arrancar y frenar fuerte, más que la velocidad. Limpia las ruedas, pon la misma aceleración para arrancar y frenar (por ejemplo 800 mm/s²) y vuelve a medir el cuadrado antes de seguir. Si aún resbala, prueba con menos.

### 2. Prueba de giros

El robot da **16 giros de 90° en el mismo sitio**: son 4 vueltas completas (1440°).

@example prueba_giros.py

Marca con cinta la dirección inicial. Al terminar, mide con un transportador cuántos grados **se pasó (+)** o **le faltaron (−)**, a lo que llamaremos `δ`.

- **Con giroscopio** (`USAR_GYRO = True`): si `δ` no es casi cero, corrige la escala del giroscopio:

```text
GYRO_SCALE = (1440 + δ) ÷ 1440
```

  Ejemplo: se pasó 10° → `1,007`; le faltaron 8° → `0,994`. En bloques, ponlo en `set up`:

@block pyb_setup_gyro_scale

  En Python, al principio del programa:

```python
hub.imu.set_scale(1.007)
```

  Si ya tenías un factor puesto, multiplícalo por el nuevo.

  Repite la prueba hasta que `δ` sea pequeño.
- **Sin giroscopio** (`USAR_GYRO = False`): el giro depende de la separación entre ruedas. Corrígela así:

```text
axle track nuevo = axle track actual × 1440 ÷ (1440 + δ)
```

### 3. Prueba de recta

@example prueba_recta.py

Mide con una regla la distancia real `d` y cuánto se desvió hacia un lado.

- Si `d` no es 1000 mm: `diámetro nuevo = diámetro actual × d ÷ 1000`.
- Si se desvía siempre hacia el mismo lado con giroscopio activado, avísalo en un informe: debería corregirlo.

### 4. Vuelve a probar el cuadrado

Con las ruedas limpias, la escala del giroscopio y las medidas corregidas, repite el cuadrado. Compara el error de cierre con el anterior.

## Prueba de ida y vuelta

@example repetir_ida_y_vuelta.py

## Medir el deslizamiento con el sensor de distancia

Los encoders solo dicen cuánto **giraron** las ruedas. Si patinan un poco al arrancar o al frenar (unos pocos por ciento, que no se ven a simple vista), el robot cree que volvió al punto de partida y en el suelo no es así. Este programa usa el **sensor de distancia contra una pared** como regla: prueba varias aceleraciones una tras otra y dice hasta cuál el robot no resbala.

Pon el robot de frente a una pared plana (o una tabla grande), perpendicular y a unos 600–700 mm, con el camino libre, y corre el programa sin tocar nada.

@example diagnostico_deslizamiento.py

- **ida / vuelta**: cuántos mm de más (+) o de menos (-) avanzó de verdad, respecto a lo pedido.
- **neto**: cuánto quedó más cerca de la pared por ciclo. Con una aceleración que no resbala debe ser casi 0.
- **ruido**: lo que varían las lecturas del sensor. Si `neto` no es varias veces mayor que el ruido, esa medida no es fiable.
- Sube `ACELS` hasta que `neto` deje de ser pequeño: el último valor que quedó dentro de la tolerancia es tu límite. Cambia `VEL` para probar otra velocidad.

## Batería

Con la batería baja los motores pierden fuerza y el robot avanza menos. Calibra y compite con la batería cargada, y vuelve a probar la recta si la cambias.
