from pybricks_xrp import *

# Diagnostico de deslizamiento: usa el sensor de distancia como regla para saber cuanto avanza el robot
# DE VERDAD (los encoders solo dicen cuanto giraron las ruedas, y si patinan no lo notan).
#
# Prepara: pon el robot de frente a una pared plana (o una tabla grande), perpendicular, a unos 600-700 mm,
# con el camino libre. Corre el programa y no toques nada: prueba varias aceleraciones, una tras otra.
#
# Para cada aceleracion hace CICLOS veces: avanza DIST mm, retrocede DIST mm, y mide la distancia a la
# pared al empezar, tras la ida y tras la vuelta (con el robot quieto, mediana de 9 lecturas).
#   ida     mm de mas (+) o de menos (-) que avanzo de verdad respecto a lo pedido
#   vuelta  lo mismo al retroceder
#   neto    cuanto se acerco a la pared por ciclo (+ = quedo mas adelante de donde empezo)
#   ruido   lo que varian las lecturas del sensor (si neto es menor que esto, no es fiable)
# Con ACEL baja, neto debe ser ~0. Sube hasta la ultima ACEL donde neto sigue pequeno: ese es tu limite.
# Despues de cada aceleracion el robot vuelve a la distancia inicial de la pared.
#
# Cambia VEL para probar otra velocidad. Un tramo es fiable si |neto| es varias veces el ruido.

RUEDA = 61.4         # mm (pon lo mismo que en tu programa)
EJE = 168            # mm
DIST = 250           # mm de cada recta
CICLOS = 4           # ida y vuelta por cada aceleracion
VEL = 1000           # mm/s
ACELS = [300, 600, 1000, 1750, 2500]    # mm/s2 a probar
PAUSA = 400          # ms de espera antes de medir
TOLERANCIA = 2.0     # mm por ciclo: hasta aqui se considera que no resbala

hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
left_motor.set_encoder(2535, True)
right_motor.set_encoder(2535, True)
drive_base = DriveBase(left_motor, right_motor, RUEDA, EJE)
drive_base.use_gyro(True)
sensor = UltrasonicSensor()


async def leer():
    """Distancia a la pared con el robot quieto: mediana de 9 lecturas. Devuelve (mm, ruido)."""
    await wait(PAUSA)
    v = []
    for _ in range(9):
        d = sensor.distance()
        if 20 < d < 3000:                    # fuera de este rango la lectura es invalida
            v.append(d)
        await wait(40)
    if len(v) < 5:
        return None, 0.0
    v.sort()
    return v[len(v) // 2], v[-1] - v[0]


async def main():
    inicio, _ = await leer()
    if inicio is None:
        print("No leo la pared: ponla de frente, entre 100 mm y 3 m.")
        return
    if inicio < DIST + 150:
        print("Estas a %d mm de la pared: ponte a mas de %d mm." % (inicio, DIST + 150))
        return
    print("pared a %d mm. Prueba %d ciclos de %d mm a %d mm/s" % (inicio, CICLOS, DIST, VEL))
    print("acel_mm/s2    ida  vuelta   neto  ruido")
    resultados = []
    for acel in ACELS:
        drive_base.settings(straight_speed=VEL, straight_acceleration=acel)
        ida = vuelta = neto = ruido = 0.0
        validos = 0
        for _ in range(CICLOS):
            d0, r0 = await leer()
            await drive_base.straight(DIST)
            d1, r1 = await leer()
            await drive_base.straight(-DIST)
            d2, r2 = await leer()
            if d0 is None or d1 is None or d2 is None:
                continue
            validos += 1
            ida += (d0 - d1) - DIST
            vuelta += (d2 - d1) - DIST
            neto += d0 - d2
            ruido = max(ruido, r0, r1, r2)
        if validos == 0:
            print("%10d  sin lectura valida" % acel)
            continue
        ida, vuelta, neto = ida / validos, vuelta / validos, neto / validos
        resultados.append((acel, neto))
        print("%10d  %+6.1f  %+6.1f  %+5.1f  %5.1f" % (acel, ida, vuelta, neto, ruido))
        # volver a la distancia inicial, despacio, para no salirse del rango
        d, _ = await leer()
        if d is not None and abs(d - inicio) > 5:
            drive_base.settings(straight_acceleration=300)
            await drive_base.straight(d - inicio)
    limite = None
    for acel, neto in resultados:
        if abs(neto) <= TOLERANCIA:
            limite = acel
        else:
            break
    if limite is None:
        print("Ninguna aceleracion quedo dentro de +-%.1f mm por ciclo: baja ACELS o revisa las ruedas." % TOLERANCIA)
    else:
        print("Limite sugerido: hasta %d mm/s2 (neto dentro de +-%.1f mm por ciclo)." % (limite, TOLERANCIA))
    print("FIN BARRIDO")


run_task(main())
