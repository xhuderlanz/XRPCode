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

> **No probado / no incluido**: la librería `pybricks_xrp` **todavía no maneja servos**. Se usan con XRPLib directamente (`Servo.get_default_servo(1)`). En la categoría Elementary de WRO los servos cuentan como motores.

## Sensores

| Sensor | En los bloques | En Python | Notas |
|---|---|---|---|
| Distancia (ultrasonido) | `distance sensor` | `UltrasonicSensor()` | Devuelve milímetros |
| Línea (reflectancia) | `light sensor` | `LightSensor(Side.LEFT)` | 0 = negro, 100 = blanco; izquierdo y derecho (el central solo en algunas versiones) |
| Giroscopio (IMU) | `get heading` | `hub.imu.heading()` | Del propio robot |
| Botón de usuario | `button is pressed` | `hub.buttons.pressed()` | Es también el botón de parada |
| LED | `light on` | `hub.light.on(Color.RED)` | |
| Zumbador | `beep at … for …` | `await hub.speaker.beep(500, 100)` | |

## El botón y el programa

Por defecto, los programas hechos con bloques usan **el botón del XRP para todo**: pulsarlo **empieza** el programa, pulsarlo de nuevo lo **detiene**, y otra pulsación lo **ejecuta otra vez** desde el principio ([Hub](#/hub/empezar-detener-y-repetir-con-el-boton)). Con `run_task()` (programas de una sola ejecución), **pulsar el botón detiene el programa**, igual que el botón central de un hub de Pybricks: se cancelan todas las tareas y los motores quedan sueltos. El botón se ignora hasta que lo sueltes después de iniciar el programa. Para esperar el botón en medio del programa, usa el bloque `wait for button press` ([Hub](#/hub/esperar-el-boton-dentro-del-programa)): mientras espera, ese botón no lo detiene.

> **Ojo**: si compites en WRO, revisa en el reglamento del año cómo debe ser el botón de inicio y parada de tu robot. Este proyecto no garantiza que cumpla.

## Dimensiones del robot

Para la base de tracción necesitas el diámetro de la rueda y la distancia entre ruedas. En el XRP estándar son **60 mm** y **155 mm** (los valores que trae el bloque). Si cambias las ruedas o armas otro robot, mídelas de nuevo; vea [Calibrar el robot](#/calibrar).
