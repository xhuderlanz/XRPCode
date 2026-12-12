# Bloques estilo Pybricks para el XRP

## Qué hay
- `pybricks_xrp.py`: librería con los mismos nombres que Pybricks (`Motor`, `DriveBase`, `wait`, `multitask`, `run_task`, `StopWatch`...). Corre sobre XRPLib.
- `../js/pybricks_look.js`: aspecto (renderer con las medidas de Pybricks, colores, íconos propios).
- `../js/pybricks_blocks.js`: los bloques, el Python que generan y la paleta.
- `simulacion/`: pruebas en el ordenador con un XRP simulado.

## Documentación
Está en `../docs/` y se abre con el mismo servidor del editor: http://127.0.0.1:8080/docs/index.html
(18 páginas: instalación, hardware, cada bloque con su Python, referencia, calibración, diferencias con Pybricks y XRPLib, solución de problemas, licencias).
Los ejemplos de la documentación están en `examples/` y se prueban con `simulacion/test_ejemplos_docs.py`.

## Instalar en el robot
1. Abre XRPCode (`python3 -m http.server 8080 --bind 127.0.0.1` dentro de `XRPCode`, luego http://127.0.0.1:8080 en Chrome).
2. Conecta el XRP y sube `pybricks_xrp.py` a la carpeta `/lib` del robot desde el panel de archivos.
3. Haz el programa con los bloques (categoría **Set up**: arrastra "set up" y "program").

## Probar en el ordenador
```bash
cd simulacion
python3 test_pybricks_xrp.py      # motores, base, gyro, multitask, botón de parada
python3 test_calibrar.py          # el programa de calibración entero, con robots de medidas conocidas
python3 test_programa_bloques.py  # el Python generado por los bloques, de punta a punta
```

## Calibrar en el robot real
Sube `examples/calibrar_robot.py`, pulsa RUN y contesta en el Shell. Va por etapas (encoder, rectas, giros, cuadrados) y al final imprime el programa con los valores de tu robot. Explicado en `../docs/pages/calibrar.md`; lo que se arregló y cómo se midió, en `../docs/pages/precision.md`.

A mano, cada ajuste por separado:
1. `HEADING_SIGN`: gira el robot a la derecha a mano; `hub.imu.heading()` debe subir. Si baja, cambia a `1`.
2. Velocidad máxima de cada motor: con el robot levantado, `await motor.calibrate()` (ajusta `control.max_speed`).
3. Ganancias: si el motor oscila al llegar, baja `kp` con `motor.control.pid(kp=...)`; si se queda corto, súbelo.
4. Sentido: en el XRP, XRPLib ya invierte el motor izquierdo; deja los dos motores de la base en `clockwise`.
5. Medidas de la base: rueda 60 mm y separación 155 mm (XRP estándar). Ajusta si giras de más o de menos.
