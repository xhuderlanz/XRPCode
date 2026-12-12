from pybricks_xrp import *
import pybricks_xrp as pb
import time

# Diagnostico del ciclo de control durante los giros. Compara configuraciones del control (CONFIGS),
# 3 giros de 90 grados cada una, y registra cada vuelta del control: cuanto tardo (dt), angulo y esfuerzo de cada
# rueda, rumbo y rumbo pedido. Sirve para ver si el control se atrasa (dt grande), si el robot se
# para a mitad del giro o si el esfuerzo cambia de signo (va a tirones).
# Pon el robot en el suelo con espacio para girar y pulsa el boton del XRP.

RUEDA = 61.5
EJE = 157
VEL_GIRO = 170
GIROS = 3
PAUSA = 500
# nombre, periodo fijo (descuenta el calculo), kp, kd. Todos sin giroscopio, para comparar el control.
CONFIGS = [
    ("A actual", False, 0.012, 0.0008),
    ("B periodo fijo", True, 0.012, 0.0008),
    ("C fijo + kd x2", True, 0.012, 0.0016),
    ("D fijo + kd x3", True, 0.012, 0.0024),
]
FIJO = [False]

hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
left_motor.set_encoder(2535, True)
right_motor.set_encoder(2535, True)
drive_base = DriveBase(left_motor, right_motor, RUEDA, EJE)

REG = []          # (t_ms desde el inicio del giro, dt_us, ang_izq, esf_izq, ang_der, esf_der, rumbo, rumbo_pedido, dur_us)
REG_ON = [False]
T0 = [0]
LIM = 260


async def ciclo_con_registro():
    """Copia del bucle de control de la libreria que ademas guarda cada vuelta en REG."""
    us = time.ticks_us
    last_us = us()
    t_calc = 0
    while True:
        await pb._sleep_ms(max(1, pb.LOOP_MS - t_calc // 1000) if FIJO[0] else pb.LOOP_MS)
        now = pb._now()
        t_us = us()
        dt = time.ticks_diff(t_us, last_us) / 1000000.0
        last_us = t_us
        if dt <= 0:
            continue
        for m in pb._MOTORS:
            m._measure(now, dt)
        for db in pb._DRIVEBASES:
            db._update(now, dt)
        for m in pb._MOTORS:
            if m._mode != "external":
                m._update(now, dt, False)
        if REG_ON[0] and len(REG) < LIM:
            db = drive_base
            REG.append((time.ticks_diff(now, T0[0]), int(dt * 1000000),
                        round(left_motor._last_angle or 0.0, 1), round(left_motor._effort, 3),
                        round(right_motor._last_angle or 0.0, 1), round(right_motor._effort, 3),
                        round(db.angle(), 2), round(db._h_ref - db._h_off, 2),
                        time.ticks_diff(us(), t_us)))
        t_calc = time.ticks_diff(us(), t_us)


pb._control_loop = ciclo_con_registro      # run_task usa este bucle en lugar del de la libreria

resultados = []


async def main():
    left_motor.control.limits(speed=2400)
    right_motor.control.limits(speed=2400)
    drive_base.settings(turn_rate=VEL_GIRO)
    drive_base.use_gyro(True)            # calibra ya el giroscopio (~1 s), con el robot quieto
    drive_base.use_gyro(False)
    print("CICLO listo. Pulsa el boton del XRP para empezar.")
    await hub.buttons.wait_for_press()
    await wait(300)
    for nombre, fijo, kp, kd in CONFIGS:
        FIJO[0] = fijo
        for m in (left_motor, right_motor):
            m.control.pid(kp, m.control.ki, kd)
        gyro = nombre
        for i in range(GIROS):
            del REG[:]
            T0[0] = pb._now()
            REG_ON[0] = True
            await drive_base.turn(90)
            t_fin = pb._diff(pb._now(), T0[0])
            await wait(PAUSA)
            REG_ON[0] = False
            resultados.append((gyro, i, t_fin, list(REG)))
    drive_base.stop()


run_task(main())

print("=== CICLO ===")
print("config               giro t_fin vueltas dt_med dt_max >25ms calc_max cambios paradas caida%  pico%  exceso  final")
for gyro, i, t_fin, rows in resultados:
    if not rows:
        print(gyro, i, "sin datos")
        continue
    dts = [r[1] for r in rows]
    cambios = 0
    for k in range(1, len(rows)):
        if rows[k][3] * rows[k - 1][3] < 0:
            cambios += 1
    # paradas: el rumbo pedido avanza pero el robot casi no se mueve en 3 vueltas seguidas (antes del fin)
    paradas = 0
    k = 3
    while k < len(rows):
        if rows[k][0] < t_fin and abs(rows[k][6] - rows[k - 3][6]) < 0.5 and abs(rows[k][7] - rows[k - 3][7]) > 2:
            paradas += 1
            k += 3
        else:
            k += 1
    h0 = rows[0][7]
    # velocidad del rumbo en ventanas de 3 vueltas, en el tramo central del giro (30-70 % de t_fin)
    vel = []
    for k in range(3, len(rows)):
        if 0.3 * t_fin <= rows[k][0] <= 0.7 * t_fin:
            dtw = rows[k][0] - rows[k - 3][0]
            if dtw > 0:
                vel.append((rows[k][6] - rows[k - 3][6]) * 1000.0 / dtw)
    caida = 100.0 * (1 - min(vel) / max(vel)) if vel and max(vel) > 0 else -1
    pico = 100.0 * (max(vel) / VEL_GIRO - 1) if vel else -1
    print("%-20s %4d %5d %7d %6d %6d %5d %8d %7d %7d %6.0f %6.0f %+7.2f %+6.2f" % (
        gyro, i + 1, t_fin, len(rows), sum(dts) // len(dts), max(dts),
        len([d for d in dts if d > 25000]), max(r[8] for r in rows), cambios, paradas,
        caida, pico, max(r[6] for r in rows) - h0 - 90, rows[-1][6] - h0 - 90))
print("=== DETALLE (primer giro de cada modo: t ms, dt us, ang_izq, esf_izq, ang_der, esf_der, rumbo, pedido, calculo us) ===")
for gyro, i, t_fin, rows in resultados:
    if i != 0:
        continue
    print("-- %s --" % gyro)
    for r in rows:
        print("%4d %6d %7.1f %+.3f %7.1f %+.3f %+7.2f %+7.2f %5d" % r)
print("=== FIN CICLO ===")
