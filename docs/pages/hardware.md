# El robot XRP

## Puertos de motor

El XRP tiene **cuatro conectores de motor con encoder**. En los bloques y en el Python se llaman `A`, `B`, `C` y `D`:

| Puerto | Conector del XRP | En XRPLib |
|---|---|---|
| `Port.A` | Motor izquierdo | motor 1 |
| `Port.B` | Motor derecho | motor 2 |
| `Port.C` | Motor 3 | motor 3 |
| `Port.D` | Motor 4 | motor 4 |

La base de tracción usa normalmente `A` y `B` (los motores de las ruedas). `C` y `D` son para mecanismos: brazos, pinzas, rodillos.

> **Importante**: el robot **no distingue** qué hay enchufado. Un conector de motor entrega potencia para un motor DC con encoder; un conector de servo entrega una señal PWM. Si enchufas un servo en un puerto de motor no funciona y puedes dañarlo, y un motor en un puerto de servo no girará. Lo que decide es el conector físico y la clase que uses en el programa.

## Servos

El XRP tiene además **conectores de servo** (hasta cuatro; la versión beta solo trae dos). Son salidas distintas, con otros pines.

Se usan con `Servo(Port.S1)` y la categoría **Servos** de los bloques ([Motores](#/motors/servos)). Un servo no mide su posición: solo recibe el ángulo al que debe ir. En la categoría Elementary de WRO los servos cuentan como motores.

## Sensores

| Sensor | En los bloques | En Python | Notas |
|---|---|---|---|
| Distancia (ultrasonido) | `distance sensor` | `UltrasonicSensor()` | Devuelve milímetros |
| Línea (reflectancia) | `light sensor` | `LightSensor(Side.LEFT, black=…, white=…)` | 0 = negro, 100 = blanco; izquierdo y derecho (la placa no tiene sensor central). Calíbralo con `calibrar_sensor_linea.py` |
| Giroscopio (IMU) | `get heading` | `hub.imu.heading()` | Del propio robot |
| Botón de usuario | `button is pressed` | `hub.buttons.pressed()` | Es también el botón de parada |
| LED | `light on` | `hub.light.on(Color.RED)` | |
| Zumbador | `beep at … for …` | `await hub.speaker.beep(500, 100)` | |

## El botón y el programa

Por defecto, los programas hechos con bloques usan **el botón del XRP para todo**: pulsarlo **empieza** el programa, pulsarlo de nuevo lo **detiene**, y otra pulsación lo **ejecuta otra vez** desde el principio; cuando el programa termina solo, termina del todo ([Hub](#/hub/empezar-detener-y-repetir-con-el-boton)). Con `run_task()` (programas de una sola ejecución), **pulsar el botón detiene el programa**, igual que el botón central de un hub de Pybricks: se cancelan todas las tareas y los motores quedan sueltos. El botón se ignora hasta que lo sueltes después de iniciar el programa. Para esperar el botón en medio del programa, usa el bloque `wait for button press` ([Hub](#/hub/esperar-el-boton-dentro-del-programa)): mientras espera, ese botón no lo detiene.

> **Ojo**: si compites en WRO, revisa en el reglamento del año cómo debe ser el botón de inicio y parada de tu robot. Este proyecto no garantiza que cumpla.

## Otros motores (por ejemplo TT con encoder)

Se pueden conectar motores que no son los del XRP, pero **no son intercambiables sin ajustes**. Compara los datos del fabricante (las cifras del XRP salen de la ficha del motor de SparkFun y las de Yahboom, de su tabla de especificaciones):

| | Motor del XRP (SparkFun) | TT con encoder de Yahboom |
|---|---|---|
| Reducción | 1:48,75 | 1:45 según la ficha; **1:48,75 medida** |
| Velocidad en vacío a 6 V | 240 rpm | 355 rpm |
| Torque | 1 kg·cm (bloqueo) | 1,2 kg·cm (nominal) |
| Corriente de bloqueo | 0,7 A | 1,4 A |
| Cuentas del encoder por vuelta | **585** | **2535** medidas (13 pulsos × 4 × 48,75); con la ficha saldrían 2340 |
| Conector | JST-SH de 6 pines (por confirmar) | PH2.0 de 6 pines |

Lo que suele fallar, de más a menos probable:

1. **Cuentas por vuelta distintas.** XRPLib supone 585 cuentas por vuelta. Con unas 2535 el robot cree que la rueda gira **cuatro veces más** de lo real: se queda en la cuarta parte del recorrido o del giro. En la librería se corrige con `Motor(Port.C, counts_per_rev=2535)`. El número real se mide, no se supone: usa el programa de abajo y después [comprueba con 10 vueltas](#/hardware/comprobar-con-10-vueltas).
2. **Encoder con el sentido invertido.** Si las cuentas bajan cuando el motor gira hacia adelante, el control corrige al revés y el motor se **desboca a toda velocidad**. Se corrige con `Motor(Port.C, reverse_encoder=True)`. (`Direction.COUNTERCLOCKWISE` invierte el motor **y** el encoder a la vez, y no arregla este caso.)
3. **Cableado.** Los dos motores tienen seis cables, pero los conectores son distintos y el riesgo está en **dónde cae el pin 1**. Datos de los fabricantes:

   | Pin | Yahboom (PH2.0-6P, su página) | Motor del XRP (hoja de la placa del encoder) | Conector *Motor R* de la placa XRP (medido) |
   |---|---|---|---|
   | 1 | Tierra del encoder | G: tierra del encoder | GND |
   | 2 | Encoder fase A | H1: señal A | IO25 (encoder B de *Motor R*) |
   | 3 | Encoder fase B | H2: señal B | IO24 (encoder A de *Motor R*) |
   | 4 | Alimentación del encoder | V: alimentación del encoder (3,3 V o 5 V según el microcontrolador) | 3V3 |
   | 5 | Motor + | M+ | MR− |
   | 6 | Motor − | M− | MR+ |

   La última columna la midió una persona siguiendo las pistas de la placa hasta el conector; los nombres de GPIO (IO24 = encoder A y IO25 = encoder B de *Motor R*) salen de la tabla de pines de SparkFun. Los otros tres conectores no se midieron.

   **Qué significa.** Tierra en el pin 1 y alimentación en el pin 4 coinciden en los tres, y los 3,3 V del XRP están dentro del rango del encoder de Yahboom (3,3 a 5 V). En los pines 2, 3, 5 y 6 los nombres aparecen cruzados (A/B y +/−), pero eso solo invierte el sentido de giro y de conteo, igual que con el motor oficial. Un adaptador **pin a pin** (1 con 1, 2 con 2, ...) es eléctricamente compatible. Lo que cambia son las cuentas por vuelta y, posiblemente, el sentido del conteo (puntos 1 y 2 de arriba).

   Un adaptador pin a pin funciona **solo si el pin 1 queda en el mismo extremo en ambos conectores**. Si el conector se invierte, la alimentación del encoder cae en el motor y al revés (1↔6, 2↔5, 3↔4), y se pueden dañar el encoder o la placa. La documentación de SparkFun llama a los conectores de seis pines *Motor L, Motor R, Motor 3 y Motor 4* y no indica cuál extremo es el pin 1: confírmalo en las etiquetas de la placa o en el esquema del [repositorio de SparkFun](https://github.com/sparkfun/SparkFun_XRP_Controller), y comprueba el adaptador con un multímetro (continuidad) **antes** de dar corriente. La prueba más directa es `probar_encoder.py`: si el motor gira pero las cuentas se quedan en 0, el problema es el cableado del encoder.
4. **Más corriente.** El motor de Yahboom consume el doble al bloquearse. Con las pilas AA, un arranque o un bloqueo puede bajar el voltaje y reiniciar la placa. Si el Shell muestra el mensaje de inicio de MicroPython a media prueba, es la señal.
5. **Velocidad máxima sin calibrar.** El motor de Yahboom es más rápido (355 rpm ≈ 2130 °/s) que la estimación de 1000 °/s de la librería. Después de arreglar lo anterior, mide `max_speed` con `calibrate()` ([Calibrar el robot](#/calibrar)).

### Medir el encoder

@example probar_encoder.py

Con las cuentas por vuelta y el sentido que mide, configura el motor:

- **En bloques:** en `set up`, después del bloque del motor, agrega **`motor … encoder … counts/turn`** ([Set up y program](#/setup/encoder-de-otro-motor)).
- **En Python:** `tt = Motor(Port.C, counts_per_rev=2535, reverse_encoder=True)`, o después de crearlo, `tt.set_encoder(2535, True)`.

El programa mide también la **velocidad aproximada** (cuentas por segundo): con esfuerzo 0,5 un motor de 355 rpm y 2535 cuentas por vuelta da unas 7500 cuentas/s, mientras que con 585 cuentas por vuelta saldrían unas 1700. Es una comprobación más fiable que girar la rueda a mano, que cambia mucho de una prueba a otra.

Con `REVERSA` en el programa de prueba usa el encoder **invertido** (`counts down` o `reverse_encoder=True`). Si con eso el robot avanza **hacia atrás**, además cambia el sentido del motor (`with forward: counterclockwise`): la dirección del encoder y la del motor se arreglan por separado.

### Comprobar con 10 vueltas

Girar una sola vuelta a mano da un número aproximado. Para afinarlo, levanta el robot, pon una marca en la rueda arriba (a las 12) y pide 10 vueltas:

```python
await left_motor.run_angle(180, 3600)
```

- Si la marca **vuelve a las 12** después de 10 vueltas, el número está bien.
- Si no, cuenta las vueltas reales: `cuentas correctas = cuentas puestas × 10 ÷ vueltas reales`. Ejemplo medido en un robot con motores de Yahboom: con 2340 la rueda dio unas 9,24 vueltas, y 2340 × 10 ÷ 9,24 ≈ 2534.

**Señal de que las cuentas están mal:** para que las rectas salgan exactas tienes que poner en `wheel` un diámetro muy distinto del que mides con la regla. En ese robot hacían falta 56,7 mm con una llanta de 61 a 62 mm; con las cuentas correctas bastan 61,4 mm. Si corriges las cuentas, corrige también `wheel`: los dos números van juntos.

## Baterías

Datos de la documentación de SparkFun para el XRP Controller actual:

| Dato | Valor |
|---|---|
| Entrada del conector de alimentación (barrel jack) | **4,8 V mínimo recomendado, 11 V máximo seguro** |
| Pack de serie | 4 pilas AA, **hasta 6 V** |
| Baterías de litio (LiPo, Li-ion, 18650) | **No se mencionan** en esa documentación |
| Tamaño y polaridad del conector | No se indican |
| Fusible del conector | Existe (puente `BYP`), pero no se indica su valor |
| Luz `LOW VOLT` | No es un indicador de batería baja: se enciende cuando el regulador de 5 V no tiene voltaje suficiente |

### Dos baterías 18650 en serie

Dos celdas en serie dan **7,4 V nominales, 8,4 V llenas y unos 6 V casi descargadas** (a 3 V por celda). Ese rango cabe dentro de lo que admite la placa (4,8 a 11 V). Pero no es una configuración que SparkFun documente, así que hay que cuidar estas cosas:

- **Polaridad y conector.** La documentación no indica el tamaño del conector ni cuál es el centro positivo. Una polaridad invertida puede dañar la placa: **comprueba con un multímetro** y usa un cable con el conector correcto.
- **Descarga profunda.** La placa **no corta** el consumo cuando una celda de litio se descarga demasiado, y la luz `LOW VOLT` no avisa. Usa **celdas con protección** (o un portapilas con circuito de protección) y no las agotes del todo.
- **Carga.** Cárgalas con un cargador adecuado para Li-ion, no dentro del robot.
- **Motores.** Los motores oficiales del XRP son de 4,5 a 9 V, y los TT de Yahboom, de 6 V (recomendado 5 a 13 V). Con 8,4 V funcionan, pero **van más rápidos y se calientan más** que con 6 V.
- **WRO 2026.** El reglamento limita la batería a 14 V y 6000 mAh (dos 18650 de 3000 mAh en serie quedan dentro de 14 V y de 3000 mAh), pero revisa lo que el reglamento del año dice sobre el tipo de batería.

### Compensación de voltaje en la librería

Para que el robot se comporte igual con 8,4 V que con 6 V, `pybricks_xrp` **limita el esfuerzo** al empezar el programa: mide la batería y, si pasa de 6 V, reduce el esfuerzo máximo en esa proporción (con 8,4 V, a un 71 %). Con 4 pilas AA no cambia nada, salvo un 6 % menos si están recién puestas (unos 6,4 V). El modo con botón imprime en el Shell el voltaje medido y el porcentaje.

```python
import pybricks_xrp
pybricks_xrp.MOTOR_VOLTAGE = None      # apaga la compensación
pybricks_xrp.MOTOR_VOLTAGE = 7.0       # o permite el equivalente a 7 V
```

> **No probado**: esta compensación se probó solo en simulación, sin un robot con dos 18650. Después de cambiar de batería, **vuelve a medir** la velocidad máxima con `calibrate()` ([Calibrar el robot](#/calibrar)).

## Dimensiones del robot

Para la base de tracción necesitas el diámetro de la rueda y la distancia entre ruedas. En el XRP estándar son **60 mm** y **155 mm** (los valores que trae el bloque). Si cambias las ruedas o armas otro robot, mídelas de nuevo; vea [Calibrar el robot](#/calibrar).
