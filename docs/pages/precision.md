# Qué arreglamos para que el robot no se desvíe

Esta página cuenta, en orden, los problemas que encontramos en un robot real, cómo se midió cada uno y cómo se arregló. Sirve para entender por qué la librería hace lo que hace y para reconocer el mismo problema en otro robot. Para calibrar el tuyo, ve directo a [Calibrar el robot](#/calibrar).

**El robot de las medidas:** placa XRP, motores TT de Yahboom, ruedas de 61 a 62 mm, 170 mm entre centros de rueda, dos baterías 18650, y la rueda loca y la batería **delante** de las ruedas con motor. Sobre una lona como la de WRO.

**La prueba de referencia:** nueve movimientos que vuelven al punto de partida (250, giro, 100, giro, −150, giro, −100, giro, −100), repetidos **10 veces seguidas**. Son 90 movimientos sin ninguna referencia externa.

| Momento | Adelante o atrás | A los lados |
|---|---|---|
| Frenando a 1750 al retroceder | 117 mm atrás | 11 mm a la izquierda |
| Todo a 800 mm/s² | 5 mm adelante | 15 a 20 mm a la derecha |
| **Todo a 800 y ruedas limpias** | **menos de 4 mm** | **menos de 4 mm** |

Después, en el programa normal del robot, terminó a unos 3 mm atrás y 5 a la izquierda.

## 1. Las cuentas del encoder no eran las de la ficha

**Síntoma:** para que las rectas salieran bien había que poner una rueda de 56,7 mm, aunque la regla decía 61 a 62.

**Causa:** la ficha del motor lleva a 2340 cuentas por vuelta, pero el motor real da unas **2535**. Con un número mal, el otro se "arregla" a la fuerza.

**Cómo se midió:** una marca en la rueda y 10 vueltas. Con 2340, la rueda daba unas 9,24 vueltas. Con 2535, la marca volvió a las 12 en las dos ruedas.

**Arreglo:** `set_encoder(2535, True)` y rueda de 61,4 mm. Si necesitas un diámetro muy distinto del que mides, sospecha de las cuentas.

## 2. La separación entre ruedas que cuenta no es la de la regla

Midiendo de centro a centro salen 170 mm, pero el robot gira como si fueran **159**. Es normal que no coincidan exactamente, porque la llanta es ancha y roza al girar; en este robot no confirmamos la causa exacta. Por eso se **mide girando**: se compara cuánto giraron las ruedas con cuánto giró de verdad el robot.

## 3. El giroscopio también tiene error

Pedir 24 giros de 90° dejaba el robot unos grados pasado o corto. Con un factor de **0,9955** (`hub.imu.set_scale`), quedó a menos de 1° después de 6 vueltas. Es un error pequeño, pero se suma en cada giro.

## 4. Tirones en pleno movimiento

**Síntoma:** a veces el robot se trababa y después aceleraba de golpe.

**Causa:** el programa llena la memoria de datos temporales. Cada 19 segundos, más o menos, la limpieza automática **congelaba el control 0,19 segundos**, a veces en medio de una recta. En el peor caso las ruedas quedaron 49° fuera de su sitio.

**Arreglo:** la librería limpia la memoria **entre movimientos, con el robot quieto**. En 10 repeticiones se pasó de 4 congelamientos en movimiento a ninguno. Se nota, como mucho, una pausa corta cada 9 segundos.

## 5. Pausas entre un movimiento y el siguiente

**Causa:** después de cada recta, el programa esperaba de 0,12 a 0,20 segundos a que las ruedas quedaran exactas.

**Arreglo:** cuando las ruedas están a menos de 5° del final, el programa sigue. El movimiento nuevo parte de donde **debía** terminar el anterior, así que el error no se suma. La espera media bajó a **0,035 segundos**. Los giros sí esperan a quedar exactos, porque tardan muy poco.

## 6. El robot resbala al frenar, y las ruedas no lo notan

Los encoders cuentan vueltas de rueda. Si la rueda se detiene y el robot sigue deslizándose, el programa cree que todo salió bien. Para verlo hace falta medir desde fuera, con la regla o con el sensor de distancia.

| Retroceder 250 mm | Corrimiento por repetición |
|---|---|
| Frenando a 1750, en un tramo | 2,9 mm |
| Frenando a 1750, en dos tramos | **9,2 mm** |
| Frenando a 800, en dos tramos | **0,2 mm** |

**Arreglo:** 800 mm/s² para arrancar y frenar, en los dos sentidos. Además, el robot alcanza su velocidad máxima justo en la mitad del recorrido y se ve suave.

**Una trampa que nos engañó:** la prueba de avanzar 250 y volver 250 salía casi perfecta con valores malos, porque el resbalón de la ida tapaba el de la vuelta. Por eso la calibración prueba con la ida en un tramo y la vuelta en dos, y después al revés.

## 7. Las ruedas sucias

Con los mismos valores, limpiar las ruedas bajó el corrimiento de lado **de 15–20 mm a menos de 4**. Es la mejora más barata de todas. Antes de limpiarlas probamos a frenar todavía más suave (500): corregía el lado, pero con las ruedas limpias dejaba el robot 16 mm atrás, así que se descartó.

**Limpia las ruedas y la rueda loca antes de calibrar y antes de cada ronda.**

## 8. El sensor de distancia que repetía una medida vieja

**Síntoma:** el sensor daba exactamente 646 mm aunque el robot se movía.

**Causa:** un fallo de XRPLib. Después de unos 9 minutos sin usar el sensor, su reloj interno da la vuelta y repite la última medida durante varios minutos.

**Arreglo:** la librería detecta el caso y mide de nuevo. Comprobado en el robot: XRPLib decía 646 y la distancia real era 569.

## Qué queda por hacer

- **Voltaje de la batería:** con esta versión de XRPLib no se puede leer, así que la compensación de voltaje no actúa. Calibra y compite con la batería cargada.
- Las medidas son de **un solo robot** y, varias de ellas, de una sola corrida. En otro robot los números serán distintos; el método es el mismo.
