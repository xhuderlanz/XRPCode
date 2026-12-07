"""
Pruebas de pybricks_xrp.py con un XRP simulado (corre en el Mac, sin robot).

    python3 test_pybricks_xrp.py

Que se simula:
  - 4 motores con inercia (constante de tiempo 60 ms), zona muerta de esfuerzo,
    velocidad maxima 900 grados/s y encoder de 585 cuentas por vuelta (como el XRP).
  - El motor 3 tiene un tope mecanico en 200 grados (para run_until_stalled).
  - El robot: ruedas de 60 mm, separacion de 155 mm. Al girar, las ruedas patinan
    (el robot gira el 90 % de lo que dicen los encoders). El gyro mide el giro real.
  - El reloj va 20 veces mas rapido que el real, para que las pruebas tarden poco.
"""
import asyncio
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pybricks_xrp as pb  # noqa: E402

SCALE = 20
pb.TIME_SCALE = SCALE

RES = 585.0


class SimMotor:
    def __init__(self, vmax=900.0, tau=0.06, stop_at=None, flip=False):
        self.angle = 0.0     # grados reales del eje
        self.omega = 0.0
        self.effort = 0.0
        self.mode = "coast"
        self.vmax = vmax
        self.tau = tau
        self.stop_at = stop_at
        self.flip = flip

    def step(self, dt):
        if self.mode == "effort":
            e = self.effort
            e = 0.0 if abs(e) < 0.06 else e        # zona muerta
            target = e * self.vmax
            self.omega += (target - self.omega) * min(dt / self.tau, 1.0)
        elif self.mode == "brake":
            self.omega *= max(0.0, 1 - dt / 0.02)
        else:
            self.omega *= max(0.0, 1 - dt / 0.15)
        self.angle += self.omega * dt
        if self.stop_at is not None and self.angle > self.stop_at:
            self.angle = self.stop_at
            self.omega = 0.0


class SimHW:
    def __init__(self, slip=0.9):
        self.t0 = time.monotonic()
        self.last = 0.0
        self.m = {1: SimMotor(), 2: SimMotor(), 3: SimMotor(stop_at=200.0), 4: SimMotor()}
        self.slip = slip
        self.heading_true = 0.0     # grados, a la derecha positivo
        self.x = 0.0
        self.y = 0.0
        self.button_pressed = False
        self.enc_factor = {}      # puerto -> factor de cuentas por vuelta respecto a 585
        self.enc_sign = {}        # puerto -> -1 si el encoder cuenta al reves
        self.button_script = None    # lista de (desde_s, hasta_s) en tiempo simulado: boton pulsado
        self.tones = []
        self.effort_log = []

    def now_ms(self):
        self._advance()
        return int(self.last * 1000)

    def now_us(self):
        self._advance()
        return int(self.last * 1000000)

    def _advance(self):
        t = (time.monotonic() - self.t0) * SCALE
        while self.last < t:
            dt = min(0.001, t - self.last)
            l0 = self._wheel_mm(1)
            r0 = self._wheel_mm(2)
            for mm in self.m.values():
                mm.step(dt)
            dl = self._wheel_mm(1) - l0
            dr = self._wheel_mm(2) - r0
            dh = math.degrees((dl - dr) / 155.0) * self.slip
            self.heading_true += dh
            ds = (dl + dr) / 2
            self.x += ds * math.cos(math.radians(self.heading_true))
            self.y -= ds * math.sin(math.radians(self.heading_true))
            self.last += dt

    def _wheel_mm(self, port):
        # XRPLib ya invierte el motor izquierdo: positivo = hacia adelante en ambos
        a = self.m[port].angle * (-1 if self.m[port].flip else 1)
        return a / 360.0 * math.pi * 60.0

    def motor_angle(self, port):
        self._advance()
        a = self.m[port].angle * self.enc_factor.get(port, 1.0)     # motor con mas cuentas por vuelta
        return math.floor(a / 360.0 * RES) / RES * 360.0 * self.enc_sign.get(port, 1)   # encoder invertido

    def motor_effort(self, port, e):
        self._advance()
        self.m[port].mode = "effort"
        self.m[port].effort = max(-1.0, min(1.0, e))
        self.effort_log.append((self.last, port, e))

    def motor_brake(self, port):
        self._advance()
        self.m[port].mode = "brake"

    def motor_coast(self, port):
        self._advance()
        self.m[port].mode = "coast"

    def imu_yaw(self):
        self._advance()
        return -self.heading_true          # XRPLib: antihorario positivo (HEADING_SIGN = -1)

    def imu_set_yaw(self, v):
        self.heading_true = -v

    def button(self):
        self._advance()
        if self.button_script is not None:
            return any(a <= self.last < b for a, b in self.button_script)
        return self.button_pressed

    def led(self, on):
        pass

    def rgb(self, r, g, b):
        pass

    def distance_mm(self):
        return 1000.0 - self.x

    def reflection(self, side):
        return 80.0

    def tone(self, f):
        self.tones.append(f)

    def battery_mv(self):
        return 6000.0


ok = True


def check(name, cond, extra=""):
    global ok
    ok &= bool(cond)
    print(("PASS" if cond else "FAIL"), name, extra)


def close(a, b, tol):
    return abs(a - b) <= tol


def fresh(slip=0.9):
    hw = SimHW(slip)
    pb.set_hardware(hw)
    return hw


def vtime(hw):
    hw._advance()
    return hw.last


# ---------------------------------------------------------------- motores
hw = fresh()
arm = pb.Motor(pb.Port.C)
grip = pb.Motor(pb.Port.D)


async def t_motor():
    await grip.run_angle(500, 360)
    a1 = grip.angle()
    await grip.run_target(300, 90)
    a2 = grip.angle()
    await grip.run_time(400, 1000, then=pb.Stop.COAST)
    await pb.wait(300)
    a3 = grip.angle()
    st = await arm.run_until_stalled(200, then=pb.Stop.COAST, duty_limit=40)
    return a1, a2, a3, st


a1, a2, a3, st = pb.run_task(t_motor())
check("run_angle 360 llega a 360", close(a1, 360, 3), "%.1f" % a1)
check("run_target 90 llega a 90", close(a2, 90, 3), "%.1f" % a2)
check("run_time 1 s a 400 grados/s avanza ~400", close(a3 - a2, 400, 60), "%.1f" % (a3 - a2))
check("run_until_stalled se detiene en el tope (200)", close(st, 200, 3), "%.1f" % st)

# ---------------------------------------------------------------- base de traccion
hw = fresh()
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)


async def t_drive():
    await db.straight(500)
    d = db.distance()
    await db.turn(90)
    h = db.angle()
    return d, h


d, h = pb.run_task(t_drive())
check("straight 500 mm", close(d, 500, 3), "%.1f" % d)
check("el robot real avanzo 500 mm", close(hw.x, 500, 5), "%.1f" % hw.x)
check("turn 90 (encoders)", close(h, 90, 2), "%.1f" % h)
check("sin gyro el giro real se queda corto por el patinaje", hw.heading_true < 85, "%.1f" % hw.heading_true)

# cuadrado encadenado
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)


async def t_square():
    for _ in range(4):
        await db.straight(300)
        await db.turn(90)
    return db.distance(), db.angle()


d, h = pb.run_task(t_square())
check("cuadrado: 1200 mm en total", close(d, 1200, 5), "%.1f" % d)
check("cuadrado: 360 grados en total", close(h, 360, 3), "%.1f" % h)
check("cuadrado: vuelve cerca del inicio", math.hypot(hw.x, hw.y) < 15, "(%.1f, %.1f)" % (hw.x, hw.y))

# arco
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)


async def t_arc():
    await db.arc(200, angle=90)
    return db.distance(), db.angle()


d, h = pb.run_task(t_arc())
check("arc radio 200, 90 grados: gira a la derecha 90", close(h, 90, 2), "%.1f" % h)
check("arc: recorre ~314 mm", close(d, 314.2, 5), "%.1f" % d)
check("arc: termina en (200, -200)", close(hw.x, 200, 8) and close(hw.y, -200, 8), "(%.1f, %.1f)" % (hw.x, hw.y))

# gyro con patinaje
hw = fresh(slip=0.9)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)
db.use_gyro(True)


async def t_gyro():
    await db.turn(90)
    await db.turn(-90, absolute=False)
    await db.turn(180, absolute=True)
    return db.angle()


h = pb.run_task(t_gyro())
check("con gyro el giro real es correcto pese al patinaje", close(hw.heading_true, 180, 3), "%.1f" % hw.heading_true)
check("turn absolute 180", close(h, 180, 2), "%.1f" % h)

# ---------------------------------------------------------------- multitask
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)
arm = pb.Motor(pb.Port.D)


async def t_multi():
    t0 = vtime(hw)
    await pb.multitask(db.straight(400), arm.run_angle(300, 720))
    par = vtime(hw) - t0
    t0 = vtime(hw)
    await db.straight(400)
    await arm.run_angle(300, 720)
    seq = vtime(hw) - t0
    return par, seq


par, seq = pb.run_task(t_multi())
check("multitask: en paralelo tarda menos que en secuencia", par < seq * 0.75, "%.2f s vs %.2f s" % (par, seq))
check("multitask: ambos terminaron", close(db.distance(), 800, 5) and close(arm.angle(), 1440, 4),
      "%.1f mm, %.1f grados" % (db.distance(), arm.angle()))

# race: cancelar para el motor
hw = fresh(slip=1.0)
arm = pb.Motor(pb.Port.D)


async def forever_line():
    while True:
        await pb.wait(10)


async def t_race():
    res = await pb.multitask(arm.run_angle(200, 3600), pb.wait(1000), race=True)
    await pb.wait(300)
    return res


res = pb.run_task(t_race())
check("race: termina con la primera tarea", res == [None, None], str(res))
check("race: el motor cancelado quedo parado", arm._mode == "coast" and arm.angle() < 400, "%.1f grados" % arm.angle())

# funcion propia (my task) dentro de multitask
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)
arm = pb.Motor(pb.Port.D)
log = []


async def mover_brazo():
    await arm.run_angle(500, 180)
    log.append(("brazo arriba", round(db.distance())))
    await arm.run_angle(500, -180)
    log.append(("brazo abajo", round(db.distance())))


async def t_task():
    await pb.multitask(db.straight(600), mover_brazo())


pb.run_task(t_task())
check("funcion propia en paralelo: el brazo se movio mientras avanzaba",
      len(log) == 2 and 0 < log[0][1] < 600 and log[1][1] < 600, str(log))

# Stop.NONE: no frena entre dos rectas
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)


async def t_none():
    await db.straight(300, then=pb.Stop.NONE)
    v_mid = db.state()[1]
    await db.straight(300)
    return v_mid, db.distance()


v_mid, d = pb.run_task(t_none())
check("then=NONE: sigue a velocidad al cambiar de recta", v_mid > 150, "%.0f mm/s" % v_mid)
check("then=NONE: llega a 600 mm", close(d, 600, 5), "%.1f" % d)

# drive y stop
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)


async def t_drive_forever():
    db.drive(150, 0)
    await pb.wait(2000)
    v = db.state()[1]
    db.stop()
    await pb.wait(500)
    return v


v = pb.run_task(t_drive_forever())
check("drive 150 mm/s", close(v, 150, 15), "%.0f mm/s" % v)
check("stop: las ruedas quedan sueltas", hw.m[1].mode == "coast" and hw.m[2].mode == "coast")

# boton de parada
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)


async def presionar():
    await pb.wait(500)
    hw.button_pressed = True


async def t_button():
    asyncio.create_task(presionar())
    await db.straight(5000)
    return "termino"


r = pb.run_task(t_button())
check("boton: detiene el programa", r is None, str(r))
check("boton: motores parados", hw.m[1].mode == "coast" and hw.m[2].mode == "coast")
check("boton: no llego a 5000 mm", db.distance() < 1000, "%.0f mm" % db.distance())

# empezar con el boton y detener con el mismo boton
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)
xhub = pb.XRPHub()
hw.button_script = [(0.5, 0.65), (3.0, 3.15)]       # 1.a pulsacion: empezar; 2.a: detener


async def t_start_button():
    t_wait = vtime(hw)
    await xhub.buttons.wait_for_press()
    ts["start"] = vtime(hw)
    ts["dist_at_start"] = db.distance()
    await db.straight(5000)
    return "termino"


ts = {}
r = pb.run_task(t_start_button())
check("boton para empezar: no empieza antes de soltar el boton", ts["start"] >= 0.65, "%.2f s" % ts["start"])
check("boton para empezar: la 1.a pulsacion no detiene el programa", close(ts["dist_at_start"], 0, 1), "%.1f mm" % ts["dist_at_start"])
check("boton para empezar: la 2.a pulsacion lo detiene", r is None and 50 < db.distance() < 900, "%.0f mm" % db.distance())
check("boton para empezar: motores sueltos al final", hw.m[1].mode == "coast")

# mantener el boton pulsado al empezar el programa no lo detiene ni lo inicia
hw = fresh(slip=1.0)
xhub = pb.XRPHub()
hw.button_script = [(0.0, 0.3), (1.0, 1.1)]          # ya pulsado al empezar; suelta; vuelve a pulsar


async def t_held():
    await xhub.buttons.wait_for_press()
    return vtime(hw)


t_held_end = pb.run_task(t_held())
check("boton ya pulsado al empezar: espera una pulsacion nueva", t_held_end is not None and t_held_end >= 1.1, str(t_held_end))

# run_with_button: el mismo boton empieza, detiene y vuelve a ejecutar
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)
hw.button_script = [(0.5, 0.65), (2.5, 2.65), (4.5, 4.65), (6.5, 6.65)]   # empezar, detener, empezar, empezar
runs = []
runs_done = []


async def main_btn():
    runs.append((vtime(hw), db.distance()))
    n = len(runs)
    if n == 3:
        raise SystemExit            # 'stop program': termina todo
    await db.straight(3000 if n == 1 else 100)
    runs_done.append(n)


try:
    pb.run_with_button(main_btn, verbose=False)
except SystemExit:
    pass
check("run_with_button: se ejecuto 3 veces", len(runs) == 3, str([round(r[0], 2) for r in runs]))
check("run_with_button: espera el boton para empezar", runs[0][0] >= 0.65, "%.2f s" % runs[0][0])
check("run_with_button: la 2.a pulsacion detuvo la 1.a ejecucion", runs_done == [2], str(runs_done))
check("run_with_button: vuelve a empezar solo con una pulsacion nueva", runs[1][0] >= 4.65 and runs[2][0] >= 6.65,
      "%.2f s, %.2f s" % (runs[1][0], runs[2][0]))
check("run_with_button: cada ejecucion empieza con distancia 0", all(abs(d) < 1 for _, d in runs), str([round(r[1], 1) for r in runs]))
check("run_with_button: motores sueltos al final", hw.m[1].mode == "coast" and hw.m[2].mode == "coast")

# un error en el programa se imprime y vuelve a esperar el boton
hw = fresh(slip=1.0)
hw.button_script = [(0.2, 0.3), (1.0, 1.1)]
fallos = []


async def main_error():
    fallos.append(1)
    if len(fallos) == 1:
        raise ValueError("error de prueba")
    raise SystemExit


import contextlib as _cl, io as _io
_buf = _io.StringIO()
with _cl.redirect_stderr(_buf):
    try:
        pb.run_with_button(main_error, verbose=False)
    except SystemExit:
        pass
check("run_with_button: un error se imprime y espera una nueva pulsacion", len(fallos) == 2 and "error de prueba" in _buf.getvalue(), str(len(fallos)))

# GYRO_SCALE corrige la escala del giroscopio
hw = fresh(slip=1.0)
hw.heading_true = 30.0
xhub = pb.XRPHub()
base_h = xhub.imu.heading()
pb.GYRO_SCALE = 1.1
scaled_h = xhub.imu.heading()
pb.GYRO_SCALE = 1.0
check("GYRO_SCALE multiplica el rumbo del giroscopio", close(base_h, 30, 0.01) and close(scaled_h, 33, 0.01), "%.2f -> %.2f" % (base_h, scaled_h))

# otro motor: mas cuentas por vuelta (por ejemplo 2340 en vez de 585)
hw = fresh(slip=1.0)
hw.enc_factor = {4: 4.0}
tt = pb.Motor(pb.Port.D, counts_per_rev=2340)


async def t_cpr():
    await tt.run_angle(300, 360)
    return tt.angle()


a = pb.run_task(t_cpr())
check("counts_per_rev: 360 grados reales con un encoder de 2340 cuentas", close(hw.m[4].angle, 360, 4), "real %.1f, base dice %.1f" % (hw.m[4].angle, a))

# encoder invertido
hw = fresh(slip=1.0)
hw.enc_sign = {4: -1}
tt2 = pb.Motor(pb.Port.D, reverse_encoder=True)


async def t_rev():
    await tt2.run_angle(300, 360)
    return tt2.angle()


a = pb.run_task(t_rev())
check("reverse_encoder: con el encoder invertido el motor llega a 360", close(hw.m[4].angle, 360, 4) and close(a, 360, 4), "real %.1f, motor dice %.1f" % (hw.m[4].angle, a))

# set_encoder despues de crear el motor, con el DriveBase ya hecho (como en el bloque de set up)
hw = fresh(slip=1.0)
hw.enc_factor = {2: 4.0}
hw.enc_sign = {2: -1}
l_m = pb.Motor(pb.Port.A)
r_m = pb.Motor(pb.Port.B)
base_tt = pb.DriveBase(l_m, r_m, 60, 155)
hw.enc_factor[1] = 1.0
r_m.set_encoder(2340, True)


async def t_set_enc():
    await base_tt.straight(300)
    return base_tt.distance()


d = pb.run_task(t_set_enc())
check("set_encoder: la base con un motor de 2340 cuentas e invertido avanza 300 mm", close(d, 300, 6) and close(hw.x, 300, 8), "%.1f, real %.1f" % (d, hw.x))

# compensacion de voltaje: solo limita cuando la bateria pasa de MOTOR_VOLTAGE
check("voltaje: 6 V, 5.2 V y 0 V no se tocan; 6.4 V baja a ~94 %",
      close(pb._voltage_scale(5.2), 1.0, 1e-9) and close(pb._voltage_scale(0.0), 1.0, 1e-9) and close(pb._voltage_scale(6.0), 1.0, 1e-9)
      and close(pb._voltage_scale(6.4), 0.9375, 1e-3))
check("voltaje: 2 baterias 18650 (8.4 V) limitan el esfuerzo a ~71 %", close(pb._voltage_scale(8.4), 0.714, 0.002), "%.3f" % pb._voltage_scale(8.4))
pb.MOTOR_VOLTAGE = None
check("voltaje: MOTOR_VOLTAGE = None lo apaga", pb._voltage_scale(8.4) == 1.0)
pb.MOTOR_VOLTAGE = 6.0

# la parte integral no se dispara (robot sujeto durante mucho tiempo)
hw = fresh(slip=1.0)
mi = pb.Motor(pb.Port.D)
mi._x_ref = 1000.0                       # el objetivo esta lejos y el motor no puede llegar
for _ in range(2000):                    # 20 s sujeto
    u_hold = mi._pid(0.0, 0.01, True)
i_part = mi.control.ki * mi._integral
check("integral acotada: aporta como mucho %.2f de esfuerzo tras 20 s sujeto" % pb.INTEGRAL_MAX, i_part <= pb.INTEGRAL_MAX + 1e-6, "%.3f" % i_part)

# StopWatch
hw = fresh()


async def t_watch():
    w = pb.StopWatch()
    await pb.wait(500)
    w.pause()
    await pb.wait(500)
    w.resume()
    await pb.wait(250)
    return w.time()


t = pb.run_task(t_watch())
check("StopWatch con pausa ~750 ms", close(t, 750, 60), "%d ms" % t)

print("ALL OK" if ok else "SOME FAILED")
