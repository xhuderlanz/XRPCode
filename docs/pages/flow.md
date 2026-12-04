# Control, lógica y matemática

Estos bloques son los de Blockly de siempre, con el aspecto de Pybricks. Producen Python normal.

## Repetir

@block controls_repeat_ext

```python
for count in range(10):
    await wait(0)
    ...
```

@block pyb_forever

@block controls_whileUntil {"fields":{"MODE":"WHILE"}}

@block controls_whileUntil {"fields":{"MODE":"UNTIL"}}

```python
while condicion:
    ...
while not condicion:
    ...
```

@block controls_for

```python
for count in range(1, 11):
    ...
```

@block controls_flow_statements

`break` sale del bucle y `continue` salta a la siguiente vuelta.

> Cada bucle de bloques agrega un `await wait(0)` para no congelar el multitask: ver [Esperar y multitask](#/wait-multitask).

## Decidir

@block controls_if

@block controls_if {"extraState":{"hasElse":true}}

```python
if distancia.distance() < 150:
    ...
else:
    ...
```

> **Ojo**: el bloque `if/else` mide un poco menos que el de Pybricks, porque usa el engranaje de Blockly para añadir `else if` y `else`, en lugar de las flechas ⌃⌄.

## Lógica

@block logic_compare

@block logic_operation

@block logic_negate

@block logic_boolean

Comparar números (`=`, `≠`, `<`, `≤`, `>`, `≥`), combinar condiciones (`and`, `or`), negar (`not`) y `true`/`false`.

## Matemática

@block math_number

@block math_arithmetic

@block math_single

@block math_round

@block math_random_int

@block math_constrain

`random_int` da un entero al azar. `constrain` limita un número entre un mínimo y un máximo, útil para limitar la corrección de un seguidor de línea.

## Texto y listas

@block text

@block text_join

@block lists_create_with

@block lists_getIndex

@block lists_setIndex

@block lists_length

## Variables

La categoría **Variables** crea variables con nombre. Una variable guarda un número, un texto o una lista.

> **Ojo**: en el menú de las variables no aparecen las de la librería (`left_motor`…); esas se crean en `set up`.
