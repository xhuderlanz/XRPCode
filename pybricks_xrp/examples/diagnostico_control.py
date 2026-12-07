from pybricks_xrp import *
import pybricks_xrp as pb

# Diagnostico del movimiento a trompicones. Avanza 600 mm y gira 90 grados registrando, cada vuelta
# del control (cada ~10 ms), el tiempo, el angulo y el esfuerzo de cada rueda. Al terminar imprime
# un resumen y 30 muestras. Copia el texto del Shell y mandalo: dice si el problema esta en el
# tiempo del control, en el encoder o en el motor.
#
# El robot en el suelo con espacio libre (60 cm). Se mueve apenas empieza.

USAR_YAHBOOM = True       # True si los dos motores son TT de Yahboom (2340 cuentas, encoder invertido)
USAR_GYRO = False         # False para aislar el giroscopio

hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
if USAR_YAHBOOM:
    left_motor.set_encoder(2340, True)
    right_motor.set_encoder(2340, True)
drive_base = DriveBase(left_motor, right_motor, 62, 153)
drive_base.settings(300, 750, 150, 750)
drive_base.use_gyro(USAR_GYRO)

pb.LOG_CONTROL = True


async def main():
    await drive_base.straight(600)
    await drive_base.turn(90)


run_task(main())

# ---------------- analisis ----------------
rows = pb._CTL_LOG
n = len(rows)
print("=== DIAGNOSTICO DEL CONTROL ===")
print("muestras:", n)
if n < 20:
    print("muy pocas muestras: el robot no llego a moverse")
else:
    dts = [r[1] / 1000.0 for r in rows]
    print("tiempo entre vueltas del control (ms): medio %.1f  min %.1f  max %.1f" % (sum(dts) / n, min(dts), max(dts)))
    lentas = len([d for d in dts if d > 20])
    print("vueltas de mas de 20 ms:", lentas, "de", n)

    def stats(xs):
        m = sum(xs) / len(xs)
        v = sum((x - m) ** 2 for x in xs) / len(xs)
        return m, math.sqrt(v), min(xs), max(xs)

    # velocidad de la rueda izquierda (grados/s) sobre ventanas de ~100 ms: entre dos vueltas
    # seguidas (14 ms) el ruido de tiempo da una variacion falsa de ~10 %
    tacum = [0.0] * n
    for i in range(1, n):
        tacum[i] = tacum[i - 1] + rows[i][1] / 1000000.0
    vel = [0.0] * n
    for i in range(7, n):
        dtv = tacum[i] - tacum[i - 7]
        vel[i] = (rows[i][2] - rows[i - 7][2]) / dtv if dtv > 0 else 0.0
    vmax = max(abs(v) for v in vel)
    # crucero = el 40 % central del tiempo en movimiento (sin las rampas de aceleracion y frenado)
    mov = [i for i in range(n) if abs(vel[i]) > 0.3 * vmax]
    crucero = []
    if len(mov) >= 20:
        a0 = mov[0] + int(0.3 * (mov[-1] - mov[0]))
        a1 = mov[0] + int(0.7 * (mov[-1] - mov[0]))
        crucero = list(range(a0, a1))
    if len(crucero) > 10:
        i0 = crucero[0]
        sv = [vel[i] for i in crucero]
        se = [rows[i][3] for i in crucero]
        m, d, lo, hi = stats(sv)
        print("RUEDA IZQ en crucero: velocidad media %.0f  desviacion %.0f (%.0f %%)  min %.0f  max %.0f grados/s" % (m, d, 100 * d / max(abs(m), 1), lo, hi))
        m, d, lo, hi = stats(se)
        print("RUEDA IZQ en crucero: esfuerzo medio %.2f  desviacion %.2f  min %.2f  max %.2f" % (m, d, lo, hi))
        bajos = len([e for e in se if abs(e) < 0.05])
        print("muestras con esfuerzo casi cero en crucero:", bajos, "de", len(se))
        print("--- 30 muestras desde el inicio del crucero: t_ms  dt_ms  vel_izq  esf_izq  esf_der ---")
        for i in range(i0, min(i0 + 30, n)):
            r = rows[i]
            print("%d  %.1f  %.0f  %.2f  %.2f" % (r[0], r[1] / 1000.0, vel[i], r[3], r[5] if len(r) > 5 else 0.0))
    else:
        print("la rueda izquierda casi no se movio")
