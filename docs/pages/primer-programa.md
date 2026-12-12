# Tu primer programa

Vamos a hacer que el robot avance 250 mm y gire 90° a la derecha.

## 1. Configurar el robot

En la categoría **Set up** arrastra el bloque grande `set up`. Ya trae dentro los dos motores de las ruedas y la base de tracción:

@block pyb_setup

Si lo arrastras desde la paleta ya vienen `left motor` (puerto A), `right motor` (puerto B) y `drive base` con rueda de 60 mm y separación de 155 mm.

## 2. Empezar el programa

Arrastra el bloque `program` y debajo pon dos bloques de la categoría **Drive base**:

@block pyb_program

@block pyb_drive_move straight

@block pyb_drive_move turn

Los números son los valores por defecto: `straight for 250 mm` y `turn by 90 °`. Se cambian haciendo clic en el óvalo blanco.

## 3. Ver el código

Pulsa el botón `</>` de abajo a la derecha del editor. El panel muestra el Python que generaron los bloques:

@example primer_programa.py

Con el modo por defecto, la última línea que genera el editor es `run_with_button(main)` en lugar de `run_task(main())`.

## 4. Ejecutar

Conecta el XRP, sube la librería si aún no lo hiciste ([Instalación](#/instalar)), guarda con **File ▸ Save to XRP** y pulsa el botón **Run** de arriba. **Después, pulsa el botón del robot para empezar** (el LED de la placa queda encendido mientras espera). Púlsalo otra vez para detenerlo y otra vez para repetir el programa. Cuando el programa termina solo, el editor vuelve a mostrar **Run**. También puedes detenerlo con **Stop** en el editor.

## Qué hace cada parte

- `await`: espera a que el movimiento termine antes de seguir. Los bloques de movimiento ya lo ponen.
- `then=Stop.HOLD` (el menú `then hold`): al terminar, el robot **se queda sujeto** en su posición. Con `coast` quedaría suelto; con `brake`, frenado.
- `run_task(main())`: ejecuta el programa **una vez** y se encarga de detener los motores al terminar o cuando alguien pulse el botón. (Los bloques generan por defecto `run_with_button(main)`, que además espera el botón para empezar y, si lo detienes con el botón, para repetir: ver [Empezar con el botón](#/hub/empezar-detener-y-repetir-con-el-boton). Los ejemplos de esta documentación usan `run_task` para correr una vez.)

## Siguientes pasos

- Un cuadrado: [Base de tracción](#/drivebase).
- Mover un brazo mientras avanza: [Esperar y multitask](#/wait-multitask).
