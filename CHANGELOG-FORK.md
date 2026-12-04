# Cambios del fork

Cambios de este fork sobre [Open-STEM/XRPCode](https://github.com/Open-STEM/XRPCode). El historial de XRPCode original está en `CHANGELOG.txt`.

## 0.1.0 · 2026-12-03

Primera versión. **Experimental: probada solo en simulación.**

### Agregado
- `js/pybricks_look.js`: renderer y tema con las medidas y colores de los bloques de Pybricks, íconos propios, botones de zoom propios y panel de Python (`</>`).
- `js/pybricks_blocks.js`: bloques de `set up`, `program`, base de tracción, motores, sensores, hub, esperas, `multitask`, tareas propias y la paleta; generador de Python (`set up` → tareas → `main()` → `run_task(main())`).
- `pybricks_xrp/pybricks_xrp.py`: librería de MicroPython (`Motor`, `DriveBase`, `multitask`, `run_task`, `StopWatch`, `XRPHub`…).
- `pybricks_xrp/examples/`: 9 ejemplos.
- `pybricks_xrp/simulacion/`: XRP simulado y pruebas (librería, programa de bloques, ejemplos de la documentación).
- `docs/`: documentación en español de 17 páginas, con los bloques dibujados en vivo y buscador.

### Cambiado
- `index.html`: carga los dos archivos nuevos de `js/`.
- `js/editor_wrapper.js`: usa el renderer y el tema de Pybricks; zoom y panel de Python propios; sin papelera (su imagen no cargaba).
- La paleta de bloques de Pybricks reemplaza a la paleta original del XRP.

### Conocido / pendiente
- Sin servos en `pybricks_xrp`.
- Valores de control (velocidad máxima, ganancias, sentido del giroscopio) sin calibrar en un robot real.
- El bloque `if/else` mide menos que el de Pybricks.
- Sin bloques para `move_by` ni batería (solo Python).
