from pybricks_xrp import *
import pybricks_xrp as pb

# Diagnostico de giros: hace GIROS giros de 90 grados a la derecha y luego los mismos a la izquierda,
# con una pausa entre giros, y mide todo lo que pasa. Al final imprime una linea por giro y, para
# los primeros giros, el detalle cada ~20 ms. Copia el Shell entero y mandalo.
#
# Columnas del resumen (grados del giroscopio salvo que se indique):
#   antes    rumbo justo antes de empezar el giro (lo pedido era el anterior multiplo de 90)
#   reves    lo maximo que se movio al lado CONTRARIO al empezar (0 = nada)
#   max      lo maximo que llego durante el giro y la pausa, respecto a lo pedido (+ = se paso)
#   fin      rumbo cuando el giro se dio por terminado, respecto a lo pedido
#   pausa    rumbo al final de la pausa, respecto a lo pedido
#   retro    cuanto se movio durante la pausa (signo: + = hacia el lado del giro)
#   t_giro   ms desde que empieza el giro hasta que se da por terminado
#   t_quieto ms hasta que el rumbo deja de moverse (cambia menos de 0.2 grados en 100 ms)
#   esf_pausa  esfuerzo medio de los motores durante la pausa (izq/der); distinto de 0 = zumbido
#   enc-gyro  diferencia entre el rumbo de los encoders y el del giroscopio al final (patinaje)
# Debajo de un giro pueden salir lineas "!! pausa": el programa se congelo ese tiempo (cuando,
# cuanto y por donde iba el giro).
#   gyro_tarde  ms que los ticks del giroscopio llegaron tarde durante el giro (XRPLib solo perdia ese giro)
#
# Pon el robot en el suelo, con espacio para girar sobre si mismo, y pulsa el boton del XRP.

GIROS = 8            # giros a cada lado
LADOS = (90, -90)    # (90,) = todos a la derecha
PAUSA = 500          # ms de pausa entre giros
DETALLE = 0          # giros (de cada lado) con el detalle cada ~40 ms (registrar mucho frena el control)
MUESTREO = 20        # ms entre medidas
LIMITE = 4000        # ms: si un giro tarda mas, se da por colgado
VEL_GIRO = 170       # grados/s
RUEDA = 61.5         # mm, diametro efectivo (medido con 1000 mm)
EJE = 157            # mm, separacion efectiva de las ruedas

hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
left_motor.set_encoder(2535, True)
right_motor.set_encoder(2535, True)
drive_base = DriveBase(left_motor, right_motor, RUEDA, EJE)

resumen = []
FILA = "%2d %+5d %+6.2f %+6.2f %+6.2f %+6.2f %+6.2f %+6.2f  %5d  %5d   %.3f/%.3f  %+6.2f  %6.0f"
detalles = []


def gyro_tarde():
    imu = pb._hw()._imu
    return getattr(imu, "pb_lost_ms", -1.0) if imu else -1.0


VISTOS = [0, 0]


def pausas(t0):
    """Imprime las pausas nuevas: momentos en que el programa se congelo (el control o el giroscopio
    llegaron tarde). t = ms desde el inicio del giro; fase = por donde iba el giro (0-100 %)."""
    imu = pb._hw()._imu
    for i in range(VISTOS[0], len(pb.LATE_LOG)):
        t, ms, fase = pb.LATE_LOG[i]
        print("   !! pausa del control: t=%d ms, %d ms, %s" % (pb._diff(t, t0), ms, fase))
    VISTOS[0] = len(pb.LATE_LOG)
    log = getattr(imu, "pb_late_log", []) if imu else []
    for i in range(VISTOS[1], len(log)):
        t, ms = log[i]
        print("   !! pausa del giroscopio: t=%d ms, %d ms" % (pb._diff(t, t0), ms))
    VISTOS[1] = len(log)


def rumbo_enc():
    return drive_base._enc_h() - drive_base._h_off


async def un_giro(n, angulo, pedido_antes, con_detalle):
    sentido = 1 if angulo > 0 else -1
    pedido = pedido_antes + angulo
    t0 = pb._now()
    h0 = drive_base.angle()
    tarde0 = gyro_tarde()
    traza = []
    reves = 0.0
    max_rel = -999.0
    esf_l = esf_r = 0.0
    n_pausa = 0

    def muestra(fase, guardar):
        nonlocal reves, max_rel
        t = pb._diff(pb._now(), t0)
        h = drive_base.angle()
        mov = (h - h0) * sentido
        if mov < reves:
            reves = mov
        rel = (h - pedido) * sentido
        if rel > max_rel:
            max_rel = rel
        if guardar and con_detalle and len(traza) < 120:
            traza.append((t, fase, round(h - pedido_antes, 2), round(drive_base._h_ref - drive_base._h_off - pedido_antes, 2),
                          round(left_motor._effort, 3), round(right_motor._effort, 3),
                          round(left_motor.angle(), 1), round(right_motor.angle(), 1)))
        return t, h

    # giro sin esperar, muestreando cada ~10 ms
    await drive_base.turn(angulo, then=Stop.HOLD, wait=False)
    k = 0
    while not drive_base.done():
        muestra("G", k % 2 == 0)       # mide cada MUESTREO ms, guarda el detalle cada 2 medidas
        k += 1
        await wait(MUESTREO)
        if pb._diff(pb._now(), t0) > LIMITE:
            # el giro no termina: muestra en que estado quedo y sigue con el siguiente
            print("!! giro %d colgado: rumbo %+.2f pedido %+.2f ref %+.2f enc %+.2f ruedas %.1f/%.1f esf %+.3f/%+.3f tarde %.0f" % (
                n, drive_base.angle(), pedido, drive_base._h_ref - drive_base._h_off, rumbo_enc(),
                left_motor.angle(), right_motor.angle(), left_motor._effort, right_motor._effort, gyro_tarde()))
            drive_base.stop()
            break
    t_giro = pb._diff(pb._now(), t0)
    h_fin = drive_base.angle()

    # pausa: muestrea y mide el esfuerzo de los motores (zumbido) y cuando deja de moverse
    hist = []
    t_quieto = None
    tp0 = pb._now()
    k = 0
    while pb._diff(pb._now(), tp0) < PAUSA:
        t, h = muestra("P", k % 2 == 0)
        esf_l += abs(left_motor._effort)
        esf_r += abs(right_motor._effort)
        n_pausa += 1
        hist.append((t, h))
        while hist and hist[0][0] < t - 100:
            hist.pop(0)
        if t_quieto is None and len(hist) > 3 and hist[-1][0] - hist[0][0] >= 90 and \
                max(x[1] for x in hist) - min(x[1] for x in hist) < 0.2:
            t_quieto = hist[0][0]
        k += 1
        await wait(MUESTREO)
    h_pausa = drive_base.angle()
    resumen.append((n, angulo, h0 - pedido_antes, reves, max_rel, (h_fin - pedido) * sentido,
                    (h_pausa - pedido) * sentido, (h_pausa - h_fin) * sentido, t_giro,
                    t_quieto if t_quieto is not None else -1,
                    esf_l / max(n_pausa, 1), esf_r / max(n_pausa, 1),
                    rumbo_enc() - drive_base.angle(), gyro_tarde() - tarde0))
    print(FILA % resumen[-1])          # cada giro se imprime al terminar, por si el programa se cuelga despues
    pausas(t0)
    if con_detalle:
        detalles.append((n, angulo, traza))
    return pedido


async def main():
    drive_base.use_gyro(True)        # calibra el giroscopio (~1 s): no muevas el robot
    left_motor.control.limits(speed=2400)
    right_motor.control.limits(speed=2400)
    drive_base.settings(turn_rate=VEL_GIRO)
    print("DIAG listo. HOLD_TOLERANCE=%s  kd=%s  LATE_S=%s  Pulsa el boton del XRP para empezar." % (
        getattr(pb, "HOLD_TOLERANCE", "?"), left_motor.control.kd, getattr(pb, "LATE_S", "no existe (libreria vieja)")))
    import gc
    t = pb._now()
    gc.collect()
    print("recoleccion de memoria: %d ms, libre %d bytes" % (pb._diff(pb._now(), t), gc.mem_free()))
    imu = pb._hw()._imu
    print("giroscopio: FIFO %s, muestra cada %.3f ms, GYRO_LAG %s s" % (
        "si" if hasattr(imu, "pb_fifo_dt") else "no", getattr(imu, "pb_fifo_dt", 0) * 1000, getattr(pb, "GYRO_LAG", "?")))
    await hub.buttons.wait_for_press()
    print(" n  giro  antes  reves    max    fin  pausa  retro  t_giro t_quieto  esf_pausa   enc-gyro gyro_tarde")
    await wait(300)
    drive_base.reset()
    hub.imu.reset_heading(0)
    pedido = 0.0
    n = 0
    for lado in LADOS:
        for i in range(GIROS):
            n += 1
            pedido = await un_giro(n, lado, pedido, i < DETALLE)
    drive_base.stop()
    print("FIFO: como mucho %s muestras de una vez" % getattr(pb._hw()._imu, "pb_fifo_max", "-"))


t_inicio = pb._now()
run_task(main())

print("=== DIAG GIROS ===")
print("vel_giro %d  pausa %d ms  rueda %.1f  eje %.1f" % (VEL_GIRO, PAUSA, RUEDA, EJE))
print(" n  giro  antes  reves    max    fin  pausa  retro  t_giro t_quieto  esf_pausa   enc-gyro gyro_tarde")
for r in resumen:
    print(FILA % r)
print("=== DETALLE (t ms, fase G=giro P=pausa, rumbo y referencia desde el inicio del giro, esfuerzo izq/der, angulo ruedas) ===")
for n, ang, traza in detalles:
    print("-- giro %d (%+d) --" % (n, ang))
    for row in traza:
        print("%4d %s %+7.2f %+7.2f %+.3f %+.3f %8.1f %8.1f" % row)
print("=== FIN DIAG ===")
