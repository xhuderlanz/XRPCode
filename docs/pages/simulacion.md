# Simulación y pruebas

Las pruebas corren el código **real** de `pybricks_xrp.py` en tu computador, sin el robot. Solo el hardware es falso. Son lo único que se ha probado de forma sistemática; en un XRP real solo se ha hecho una primera prueba de que el robot se mueve.

## Cómo ejecutarlas

Desde la carpeta `pybricks_xrp/simulacion` (solo hace falta Python 3):

```bash
python3 test_pybricks_xrp.py      # motores, base, gyro, multitask, botón de parada
python3 test_programa_bloques.py  # el Python generado por los bloques
python3 test_ejemplos_docs.py     # cada ejemplo de esta documentación
python3 test_calibrar.py          # la calibración completa, con robots de medidas conocidas
```

Cada línea dice `PASS` o `FAIL`, y al final `ALL OK` si todo pasó.

## Qué se simula

| Pieza real | En la simulación |
|---|---|
| Motores del XRP | Cuatro motores con inercia (60 ms), zona muerta de potencia, velocidad máxima de 900 °/s y encoder de 585 cuentas por vuelta |
| Tope mecánico | El motor `C` tiene un tope en 200° para probar `run_until_stalled` |
| Robot | Ruedas de 60 mm, eje de 155 mm. Al girar patinan: el giro real es el 90 % de lo que dicen los encoders |
| Giroscopio | Mide el giro real, no el de los encoders |
| Sensores | Distancia, reflectancia fija, botón y zumbador |
| Reloj | Va 20 veces más rápido que el real |

## Qué NO demuestran

- Que los motores reales respondan como los simulados. El simulador es mucho más amable que un robot de verdad.
- Que XRPLib, `asyncio` y el giroscopio funcionen igual en tu firmware.
- Que las ganancias por defecto sirvan en tu robot.
- Que el editor cargue los bloques en tu navegador; eso se prueba abriendo el editor.

Por eso existe la guía de [calibración](#/calibrar).

## Qué se comprueba

- Avanzar 500 mm, girar 90° y cerrar un cuadrado de 4 × 300 mm volviendo al punto de partida.
- Una curva (`arc`) llega al punto esperado.
- Con giroscopio, un giro es correcto aunque las ruedas patinen.
- `multitask`: en paralelo tarda menos que en secuencia, y al cancelar una rama el motor se detiene.
- `then=Stop.NONE` no frena entre dos rectas.
- El botón del robot detiene el programa y los motores.
- `run_until_stalled` se detiene en el tope.
- Cada ejemplo de la documentación termina y deja el robot donde se espera.
