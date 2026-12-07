from pybricks_xrp import *
import pybricks_xrp as pb

# Diagnostico de rectas: va y vuelve VECES veces (como un programa de prueba) y mide cada recta.
# Sirve para saber si el robot se queda corto o largo por el control (encoders) o porque las ruedas
# patinan, y por que se desvia hacia un lado. Al final imprime una linea por recta.
#
# Columnas (mm salvo que se indique):
#   pedido    distancia pedida
#   enc       distancia que midieron los encoders al terminar (si es igual a pedido, el control cumplio)
#   max       lo maximo que llego durante la recta y la pausa (pasarse = frenada que no alcanza)
#   rumbo_min / rumbo_max   grados del giroscopio durante la recta, respecto al rumbo inicial
#   rumbo_fin  grados al final de la pausa (lo que se torcio la recta)
#   lateral   desvio lateral estimado en mm (+ = derecha), con el rumbo medido durante la recta
#   t         ms que tardo la recta
#   izq/der   grados que giro cada rueda (si son distintos, una rueda patina o va mas lenta)
#
# Al final: suma del avance (lo que el robot cree que se movio hacia adelante) y del desvio lateral.
# Compara con lo que mides con una regla.

RUEDA = 60           # mm (pon lo mismo que en tu programa)
EJE = 168            # mm
DIST = 250           # mm de cada recta
VECES = 10
VEL = 850            # mm/s
ACEL = 1250          # mm/s2
PAUSA = 500          # ms
MUESTREO = 20        # ms entre medidas

hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
left_motor.set_encoder(2340, True)
right_motor.set_encoder(2340, True)
drive_base = DriveBase(left_motor, right_motor, RUEDA, EJE)

FILA = "%2d %+5d %+7.1f %+7.1f %+6.2f %+6.2f %+6.2f %+6.1f %5d  %7.1f %7.1f"
total = [0.0, 0.0]       # avance y lateral acumulados (mm), segun encoders + giroscopio
resumen = []


async def una_recta(n, dist):
    import math
    d0 = drive_base.distance()
    h0 = drive_base.angle()
    l0, r0 = left_motor.angle(), right_motor.angle()
    t0 = pb._now()
    hmin = hmax = 0.0
    dmax = 0.0
    lateral = 0.0
    avance = 0.0
    last_d = 0.0
    sentido = 1 if dist > 0 else -1

    def muestra():
        nonlocal hmin, hmax, dmax, lateral, avance, last_d
        d = drive_base.distance() - d0
        h = drive_base.angle() - h0
        hmin = min(hmin, h)
        hmax = max(hmax, h)
        dmax = max(dmax, d * sentido)
        paso = d - last_d
        last_d = d
        # el rumbo positivo es a la derecha (como Pybricks)
        avance += paso * math.cos(math.radians(h))
        lateral += paso * math.sin(math.radians(h))

    await drive_base.straight(dist, then=Stop.HOLD, wait=False)
    while not drive_base.done():
        muestra()
        await wait(MUESTREO)
    t = pb._diff(pb._now(), t0)
    tp = pb._now()
    while pb._diff(pb._now(), tp) < PAUSA:
        muestra()
        await wait(MUESTREO)
    muestra()
    enc = drive_base.distance() - d0
    total[0] += avance
    total[1] += lateral
    fila = (n, dist, enc, dmax * sentido, hmin, hmax, drive_base.angle() - h0, lateral, t,
            left_motor.angle() - l0, right_motor.angle() - r0)
    resumen.append(fila)
    print(FILA % fila)
    for i in range(len(pb.LATE_LOG) - VISTOS[0]):
        tt, ms, fase = pb.LATE_LOG[VISTOS[0] + i]
        print("   !! pausa del control: t=%d ms, %d ms, %s" % (pb._diff(tt, t0), ms, fase))
    VISTOS[0] = len(pb.LATE_LOG)


VISTOS = [0]


async def main():
    drive_base.use_gyro(True)          # calibra el giroscopio (~1 s): no muevas el robot
    left_motor.control.limits(speed=2400)
    right_motor.control.limits(speed=2400)
    drive_base.settings(straight_speed=VEL, straight_acceleration=ACEL)
    print("RECTAS listo. rueda %s eje %s vel %s acel %s. Marca la posicion y pulsa el boton." % (RUEDA, EJE, VEL, ACEL))
    await hub.buttons.wait_for_press()
    await wait(500)
    drive_base.reset()
    VISTOS[0] = len(pb.LATE_LOG)
    print(" n pedido     enc     max rum_min rum_max rum_fin lateral     t    izq_gr  der_gr")
    n = 0
    for i in range(VECES):
        for d in (DIST, -DIST):
            n += 1
            await una_recta(n, d)
    drive_base.stop()
    print("TOTAL segun el robot: avance %+.1f mm, lateral %+.1f mm (+ = derecha), rumbo final %+.2f grados" % (
        total[0], total[1], drive_base.angle()))


run_task(main())
print("=== FIN RECTAS ===")
