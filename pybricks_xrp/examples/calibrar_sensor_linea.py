# Mide lo que lee cada sensor de linea del XRP sobre tu BLANCO y sobre tu NEGRO, y averigua cual es el de
# tu IZQUIERDA y cual el de tu DERECHA.
#
# Pulsa RUN y sigue las instrucciones en el Shell (escribe Enter para pasar al siguiente paso). El robot no se
# mueve: solo lo colocas tu. Al final te da el Python listo (o los numeros para el bloque "light sensor" de
# set up) y te deja ver las lecturas ya corregidas.
#
# "Izquierda" y "derecha" son las TUYAS: mirando el robot desde atras, hacia donde avanza. Si en tu montaje el
# sensor que XRPLib llama LEFT queda a tu derecha, el programa lo detecta y te da los lados cambiados.
#
# Hazlo sobre la misma superficie y con la misma luz que vas a usar: cambian de una lona a otra.
import time
from pybricks_xrp import *

crudo = {Side.LEFT: LightSensor(Side.LEFT), Side.RIGHT: LightSensor(Side.RIGHT)}      # sin corregir
NOMBRE = {Side.LEFT: "Side.LEFT", Side.RIGHT: "Side.RIGHT"}
OTRO = {Side.LEFT: Side.RIGHT, Side.RIGHT: Side.LEFT}
MUESTRAS = 25


def lee():
    """Mediana de varias lecturas de los dos sensores, y cuanto varian: asi no pesa una lectura rara."""
    x = {Side.LEFT: [], Side.RIGHT: []}
    for _ in range(MUESTRAS):
        for lado in x:
            x[lado].append(crudo[lado].raw())
        time.sleep(0.02)
    mediana, ruido = {}, 0.0
    for lado, v in x.items():
        v.sort()
        mediana[lado] = v[len(v) // 2]
        ruido = max(ruido, v[-1] - v[0])
    if ruido > 8:
        print("   Varia mucho: que el robot no se mueva y que no le de una sombra, y repite el programa.")
    return mediana


print("\nCALIBRAR LOS SENSORES DE LINEA")
print("Pon el robot en el suelo, en su sitio de trabajo. Cada paso se mide con el robot QUIETO.")
print("Izquierda y derecha son las TUYAS: mirando el robot desde atras, hacia donde avanza.\n")
input("1. Pon los DOS sensores sobre el BLANCO (el suelo, sin linea). Pulsa Enter: ")
blanco = lee()
print("   Blanco: %.1f y %.1f" % (blanco[Side.LEFT], blanco[Side.RIGHT]))
input("2. Pon el sensor de tu IZQUIERDA sobre el NEGRO (el de la derecha, sobre blanco). Pulsa Enter: ")
v = lee()
caida = {lado: blanco[lado] - v[lado] for lado in v}
izq = Side.LEFT if caida[Side.LEFT] > caida[Side.RIGHT] else Side.RIGHT
der = OTRO[izq]
negro = {izq: v[izq]}
print("   El que tapaste lee %.1f (sobre blanco leia %.1f)." % (v[izq], blanco[izq]))
if caida[izq] - caida[der] < 10:
    print("   Los dos sensores bajaron parecido: no se sabe cual tapaste. Pon el negro SOLO bajo uno y repite.")
    raise SystemExit
input("3. Ahora el sensor de tu DERECHA sobre el NEGRO (el de la izquierda, sobre blanco). Pulsa Enter: ")
v = lee()
negro[der] = v[der]
print("   El que tapaste lee %.1f (sobre blanco leia %.1f)." % (v[der], blanco[der]))
if blanco[der] - v[der] < caida[izq] * 0.4 or blanco[der] - v[der] < 5:
    print("   No bajo el sensor que esperaba: asegurate de tapar el de tu derecha y repite el programa.")
    raise SystemExit

print("\n=== RESULTADO ===")
buenos = True
for nombre, lado in (("de tu izquierda", izq), ("de tu derecha", der)):
    dif = blanco[lado] - negro[lado]
    print("Sensor %-15s (XRPLib: %-10s) negro %5.1f   blanco %5.1f   diferencia %4.1f" % (nombre, NOMBRE[lado], negro[lado], blanco[lado], dif))
    if dif < 8:
        buenos = False
        print("   Casi no hay diferencia entre negro y blanco: acerca el sensor al suelo (unos 5 a 10 mm),")
        print("   revisa que la linea sea negra y mate, o que no haya mucha luz de frente.")
    elif dif < 20:
        print("   Poco contraste (sirve, pero con mas ruido): si puedes, acerca el sensor al suelo (5 a 10 mm).")
if not buenos:
    print("\nNo se calibro: arregla lo de arriba y vuelve a pulsar RUN.")
    raise SystemExit
if izq == Side.RIGHT:
    print("\nOJO: en tu robot XRPLib llama %s al sensor de tu izquierda. Es normal si lo montaste asi;" % NOMBRE[izq])
    print("con las lineas de abajo, 'izquierdo' es SIEMPRE el de tu izquierda.")

izquierdo = LightSensor(izq, black=round(negro[izq]), white=round(blanco[izq]))
derecho = LightSensor(der, black=round(negro[der]), white=round(blanco[der]))
print("\nEn el bloque light sensor de set up (uno por sensor; el nombre lo eliges tu):")
print("   izquierdo: on %s   black %d   white %d" % (NOMBRE[izq], round(negro[izq]), round(blanco[izq])))
print("   derecho:   on %s   black %d   white %d" % (NOMBRE[der], round(negro[der]), round(blanco[der])))
print("\nO en Python:")
print("sensor_izquierdo = LightSensor(%s, black=%d, white=%d)" % (NOMBRE[izq], round(negro[izq]), round(blanco[izq])))
print("sensor_derecho = LightSensor(%s, black=%d, white=%d)" % (NOMBRE[der], round(negro[der]), round(blanco[der])))
print("\nCon eso, 0 es tu linea y 100 tu suelo en los dos sensores, y 50 es el borde de la linea.")
print("\nPrueba: mueve el robot a mano sobre la linea. Se muestra durante 8 segundos.")
for _ in range(32):
    print("   izquierdo %5.1f    derecho %5.1f" % (izquierdo.reflection(), derecho.reflection()))
    time.sleep(0.25)
