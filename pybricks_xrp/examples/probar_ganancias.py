from pybricks_xrp import *
import pybricks_xrp as pb
import math

# Compara configuraciones del control. Hace 6 pruebas (5 de unos 500 mm, avanza-retrocede, y una
# sin control) y al final imprime UNA linea por prueba. Copia el Shell y mandalo.
#
# La velocidad maxima (max_speed) decide cuanta potencia "prevista" se manda para cada velocidad:
# si es mucho menor que la real, el robot arranca con un tiron y se pasa de velocidad (pico alto).
# F: SIN control (potencia fija, "lazo abierto"): muestra si la velocidad oscila por la mecanica.
#
# En el suelo, bateria cargada, 60 cm libres al frente y 20 cm libres detras. Se mueve apenas empieza.

USAR_YAHBOOM = True       # True si los dos motores son TT de Yahboom (2340 cuentas, encoder invertido)

hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
if USAR_YAHBOOM:
    left_motor.set_encoder(2340, True)
    right_motor.set_encoder(2340, True)
drive_base = DriveBase(left_motor, right_motor, 62, 153)
drive_base.settings(300, 750, 150, 750)
drive_base.use_gyro(False)

# nombre, kp, ki, kd, integral tambien en marcha, PWM (Hz o None), giroscopio, max_speed (grados/s)
# Con las mediciones de un robot con TT de Yahboom, la velocidad real era de ~2400 grados/s por
# unidad de esfuerzo; si tus motores son otros, mide el tuyo con calibrar_velocidad.py.
CONFIGS = [
    ("A max_speed 1000", 0.012, 0.04, 0.0008, False, None, False, 1000),
    ("B max_speed 2400", 0.012, 0.04, 0.0008, False, None, False, 2400),
    ("C max 2400, kd menor", 0.012, 0.04, 0.0003, False, None, False, 2400),
    ("D max 2400 + giroscopio", 0.012, 0.04, 0.0008, False, None, True, 2400),
    ("E max 2400, kp menor", 0.008, 0.04, 0.0008, False, None, False, 2400),
]
DUTY_ABIERTO = 25         # % de potencia de la prueba sin control
resultados = []
pb.LOG_CONTROL = True


async def main():
    for i, cfg in enumerate(CONFIGS):
        nombre, kp, ki, kd, integ, pwm, gyro, vmax = cfg
        for m in (left_motor, right_motor):
            m.control.pid(kp, ki, kd)
            m.control.limits(speed=vmax)
        pb.INTEGRATE_MOVING = integ
        pb.set_pwm_frequency(pwm)
        drive_base.use_gyro(gyro)
        del pb._CTL_LOG[:]
        await drive_base.straight(500 if i % 2 == 0 else -500)
        await wait(300)
        resultados.append((nombre, list(pb._CTL_LOG)))
        await wait(800)
    # F: sin control. Potencia fija hacia atras 1.2 s (el ultimo avance fue hacia adelante)
    drive_base.use_gyro(False)
    pb.set_pwm_frequency(None)
    pb.INTEGRATE_MOVING = False
    del pb._CTL_LOG[:]
    left_motor.dc(-DUTY_ABIERTO)
    right_motor.dc(-DUTY_ABIERTO)
    await wait(1200)
    left_motor.stop()
    right_motor.stop()
    resultados.append(("F sin control (dc %d %%)" % DUTY_ABIERTO, list(pb._CTL_LOG)))


run_task(main())


def velocidades(rows, ventana=7):
    """Velocidad (grados/s) de cada rueda sobre ventanas de ~100 ms con el tiempo acumulado
    del control. Medir entre dos vueltas seguidas (14 ms) da mucho ruido por pequenas
    diferencias de tiempo; asi se ve el movimiento real."""
    n = len(rows)
    tacum = [0.0] * n
    for i in range(1, n):
        tacum[i] = tacum[i - 1] + rows[i][1] / 1000000.0
    vl = [0.0] * n
    vr = [0.0] * n
    for i in range(ventana, n):
        dt = tacum[i] - tacum[i - ventana]
        if dt > 0:
            vl[i] = (rows[i][2] - rows[i - ventana][2]) / dt
            vr[i] = (rows[i][4] - rows[i - ventana][4]) / dt
    return vl, vr


def stats(xs):
    m = sum(xs) / len(xs)
    d = math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))
    return m, d


print("=== COMPARACION ===")
print("velocidad medida sobre ventanas de ~100 ms. vel = grados/s de la rueda izquierda; izq, der, prom = variacion")
print("(desviacion/media) de cada")
print("rueda y de su promedio; corr = correlacion izq-der (positiva: oscilan juntas; negativa: el")
print("robot serpentea); cruces = oscilaciones por segundo; pico = cuanto se pasa la velocidad maxima de la media")
for nombre, rows in resultados:
    n = len(rows)
    if n < 20:
        print(nombre, ": muy pocas muestras")
        continue
    vl, vr = velocidades(rows)
    vl = [abs(v) for v in vl]
    vr = [abs(v) for v in vr]
    # crucero = el 40 % central del tiempo en movimiento (sin las rampas de aceleracion y frenado)
    mov = [i for i in range(n) if vl[i] > 0.3 * max(vl)]
    if len(mov) < 20:
        print(nombre, ": casi no se movio")
        continue
    a0 = mov[0] + int(0.3 * (mov[-1] - mov[0]))
    a1 = mov[0] + int(0.7 * (mov[-1] - mov[0]))
    idx = list(range(a0, a1))
    if len(idx) < 10:
        print(nombre, ": no llego a velocidad de crucero")
        continue
    sl = [vl[i] for i in idx]
    sr = [vr[i] for i in idx]
    sp = [(vl[i] + vr[i]) / 2 for i in idx]
    ml, dl = stats(sl)
    mr, dr = stats(sr)
    mp, dp = stats(sp)
    cov = sum((sl[k] - ml) * (sr[k] - mr) for k in range(len(sl))) / len(sl)
    corr = cov / (dl * dr) if dl > 0 and dr > 0 else 0.0
    sentido = 1 if rows[-1][2] >= rows[0][2] else -1
    se = [rows[i][3] * sentido for i in idx]
    cruces = len([1 for k in range(1, len(sl)) if (sl[k] - ml) * (sl[k - 1] - ml) < 0])
    seg = len(idx) * (sum(rows[i][1] for i in idx) / 1000000.0) / len(idx)
    pico = max([vl[i] for i in mov])
    print("%-26s vel %4.0f  izq %4.1f %%  der %4.1f %%  prom %4.1f %%  corr %+.2f  esfuerzo %.2f..%.2f  cruces %.1f/s  pico %+.0f %%" % (
        nombre, ml, 100 * dl / max(ml, 1), 100 * dr / max(mr, 1), 100 * dp / max(mp, 1), corr, min(se), max(se), cruces / 2.0 / max(seg, 0.1), 100 * (pico - ml) / max(ml, 1)))
