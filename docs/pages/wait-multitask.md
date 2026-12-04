# Esperar y multitask

**Multitask** es lo que permite hacer dos cosas a la vez: avanzar mientras un brazo se mueve, seguir una línea mientras una pinza se cierra, etc. Funciona igual que en Pybricks.

## Esperar

@block pyb_wait

```python
await wait(1000)    # 1000 ms
```

@block pyb_wait_until

```python
while not (distancia.distance() < 150):
    await wait(10)
```

`wait until` espera a que la condición sea cierta. Mientras espera, **las demás tareas siguen**.

@block pyb_wait_forever

```python
while True:
    await wait(1000)
```

Se queda aquí para siempre. Sirve al final de una tarea que no debe terminar.

## Repetir para siempre

@block pyb_forever

```python
while True:
    ...
```

Repite sus bloques sin terminar. Dentro del bucle el editor agrega un `await wait(0)` automático para que las otras tareas puedan correr (ver más abajo, [cómo funciona](#/wait-multitask/como-funciona)).

## multitask

@block pyb_multitask

```python
async def _task_1():
    await drive_base.straight(300)
    await drive_base.turn(90)

async def _task_2():
    await mover_brazo()

await multitask(_task_1(), _task_2(), race=False)
```

Ejecuta varias ramas **al mismo tiempo**. Los botones `+` y `−` del bloque agregan o quitan ramas (de 2 a 6). El menú elige cuándo termina:

| Opción | Python | Termina cuando… |
|---|---|---|
| `all` | `race=False` | terminan **todas** las ramas |
| `one` | `race=True` | termina **la primera**; las demás se **cancelan** |

Cuando se cancela una rama, **los motores que estaba moviendo se detienen** (quedan sueltos). Así, "ir hasta que veas un obstáculo" se hace con `one`: una rama avanza, otra espera el obstáculo.

> **Importante**: dentro de una rama, los bloques se ejecutan **uno tras otro**, como siempre. Lo que va en paralelo son las ramas entre sí. No pongas **dos ramas moviendo el mismo motor**: se pelean por él.

## Tareas propias

@block pyb_task

@block pyb_call

Un bloque `my task` es una **función**: un grupo de bloques con nombre que puedes reutilizar. Se pone suelto en el espacio de trabajo (no dentro de `program`), con su nombre y sus bloques. Con `call` la ejecutas en cualquier lugar, también como rama de un `multitask`.

```python
async def mover_brazo():
    await arm.run_angle(500, 180)
    await arm.run_angle(500, -180)

# ...
await mover_brazo()                                      # call
await multitask(drive_base.straight(400), mover_brazo()) # call dentro de multitask
```

### Ejemplo: brazo mientras avanza

@example multitask_brazo.py

## Cómo funciona

Todo el programa usa `async` y `await` de Python. Esto es **multitarea cooperativa**: no hay hilos. Cada tarea corre hasta que llega a un `await` (una espera) y entonces cede el turno a las demás. El robot parece hacer todo a la vez porque cada turno dura una fracción de milisegundo.

Dos reglas importantes:

1. **Nunca uses `time.sleep()` ni `sleep_ms()`**: detienen **todo**, incluido el control de los motores, y el robot se queda sin corregir. Usa siempre `await wait(...)`.
2. **Un bucle en Python debe tener un `await` dentro.** Los bloques `repeat`, `forever` y `repeat while/until` ya agregan `await wait(0)` solos. Si escribes un `while` a mano sin `await`, el programa se congela.

> **Cuidado**: si una función `async` se llama sin `await` y sin `multitask`, no se ejecuta, y puede que no veas ningún error. Los bloques ya lo hacen bien; el problema solo aparece al escribir Python a mano.

### Variables dentro de tareas

Si una variable se usa en `program` y en una tarea, el editor agrega `global nombre` en cada función para que compartan el mismo valor.

### Cuánto "a la vez" es

El control de los motores corre cada **10 ms**, repartido entre todas las tareas. Si una tarea tarda mucho en hacer una cuenta pesada sin ceder el turno, todas las demás esperan. Para un robot de competencia, cuando haya muchas tareas, mide si el seguimiento de línea sigue siendo suave ([Calibrar el robot](#/calibrar)).

## Ejemplo: tareas con carrera

@example hasta_obstaculo.py
