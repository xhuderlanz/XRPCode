# pybricks_xrp.py
# Parte del fork de XRPCode con bloques estilo Pybricks. Licencia: GNU GPL 3 (ver LICENSE).
# Archivo nuevo, 2026-12-03. Usa XRPLib (GPL 3). No contiene codigo de Pybricks.
# Una libreria con la misma forma de usar que Pybricks, para el robot XRP.
# La generan los bloques "estilo Pybricks" de XRPCode, pero tambien se puede usar a mano.
#
#   from pybricks_xrp import *
#   left = Motor(Port.A, Direction.COUNTERCLOCKWISE)
#   right = Motor(Port.B)
#   drive_base = DriveBase(left, right, 60, 155)
#
#   async def main():
#       await drive_base.straight(200)
#       await multitask(drive_base.turn(90), arm.run_angle(500, 90))
#
#   run_task(main())
#
# No es codigo de Pybricks: es una implementacion propia que copia sus nombres y su comportamiento.
# Lo marcado con "CALIBRAR" depende del robot real y hay que comprobarlo.

try:
    import asyncio
except ImportError:  # MicroPython antiguo
    import uasyncio as asyncio
import math
import time

# ---------------------------------------------------------------------------
# Constantes al estilo Pybricks
# ---------------------------------------------------------------------------


class Port:
    A = 1   # motor izquierdo del XRP
    B = 2   # motor derecho del XRP
    C = 3   # motor 3
    D = 4   # motor 4


class Direction:
    CLOCKWISE = 1
    COUNTERCLOCKWISE = -1


class Stop:
    COAST = 0
    BRAKE = 1
    HOLD = 2
    NONE = 3          # no frena: sigue a la velocidad del movimiento
    COAST_SMART = 4   # como COAST (se acepta por compatibilidad)


class Button:
    CENTER = "center"


class Side:
    LEFT = "left"
    RIGHT = "right"
    MIDDLE = "middle"


class Color:
    NONE = (0, 0, 0)
    RED = (255, 0, 0)
    ORANGE = (255, 90, 0)
    YELLOW = (255, 200, 0)
    GREEN = (0, 255, 0)
    CYAN = (0, 255, 255)
    BLUE = (0, 0, 255)
    VIOLET = (150, 0, 255)
    MAGENTA = (255, 0, 150)
    WHITE = (255, 255, 255)


LOOP_MS = 10            # periodo del control de motores
TIME_SCALE = 1          # solo para las pruebas en el ordenador (acelera el reloj)
HEADING_SIGN = -1       # CALIBRAR: Pybricks cuenta el giro a la derecha como positivo
GYRO_SCALE = 1.0        # CALIBRAR: corrige el error de escala del giroscopio (ver docs: Calibrar el robot)

# ---------------------------------------------------------------------------
# Acceso al hardware. En el XRP usa XRPLib; en las pruebas se reemplaza.
# ---------------------------------------------------------------------------


class _XRPHardware:
    def __init__(self):
        from XRPLib.encoded_motor import EncodedMotor
        from XRPLib.board import Board
        self._EncodedMotor = EncodedMotor
        self._board = Board.get_default_board()
        self._motors = {}
        self._imu = None
        self._range = None
        self._refl = None
        self._buzzer = None

    def _m(self, port):
        m = self._motors.get(port)
        if m is None:
            m = self._EncodedMotor.get_default_encoded_motor(port)
            self._motors[port] = m
        return m

    def now_ms(self):
        return time.ticks_ms()

    def motor_angle(self, port):
        return self._m(port).get_position() * 360.0

    def motor_effort(self, port, effort):
        self._m(port).set_effort(effort)

    def motor_brake(self, port):
        self._m(port).brake()

    def motor_coast(self, port):
        self._m(port).coast()

    def imu_yaw(self):
        if self._imu is None:
            from XRPLib.imu import IMU
            self._imu = IMU.get_default_imu()
        return self._imu.get_yaw()

    def imu_set_yaw(self, value):
        self.imu_yaw()
        self._imu.set_yaw(value)

    def button(self):
        return self._board.is_button_pressed()

    def led(self, on):
        if on:
            self._board.led_on()
        else:
            self._board.led_off()

    def rgb(self, r, g, b):
        try:
            self._board.set_rgb_led(r, g, b)
        except Exception:
            self.led(r or g or b)

    def distance_mm(self):
        if self._range is None:
            from XRPLib.rangefinder import Rangefinder
            self._range = Rangefinder.get_default_rangefinder()
        return self._range.distance() * 10.0

    def reflection(self, side):
        if self._refl is None:
            from XRPLib.reflectance import Reflectance
            self._refl = Reflectance.get_default_reflectance()
        if side == Side.LEFT:
            v = self._refl.get_left()
        elif side == Side.RIGHT:
            v = self._refl.get_right()
        else:
            v = self._refl.get_middle()
        return (1.0 - v) * 100.0     # Pybricks: 100 = blanco

    def tone(self, freq):
        if self._buzzer is None:
            from XRPLib.buzzer import Buzzer
            self._buzzer = Buzzer.get_default_buzzer()
        pwm = self._buzzer._pwm
        if freq > 0:
            pwm.freq(int(freq))
            pwm.duty_u16(32768)
        else:
            pwm.duty_u16(0)

    def battery_mv(self):
        return self._board.get_battery_voltage() * 1000.0


_HW = None


def _hw():
    global _HW
    if _HW is None:
        _HW = _XRPHardware()
    return _HW


def set_hardware(hw):
    """Solo para pruebas: usa otro hardware (simulado)."""
    global _HW
    _HW = hw
    _MOTORS.clear()
    _DRIVEBASES.clear()
    _BTN_HOLD[0] = 0


def _now():
    return _hw().now_ms()


def _diff(a, b):
    try:
        return time.ticks_diff(a, b)
    except AttributeError:
        return a - b


async def _sleep_ms(ms):
    await asyncio.sleep(ms / 1000.0 / TIME_SCALE)


def _clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def _sign(x):
    return 1 if x > 0 else -1 if x < 0 else 0


# ---------------------------------------------------------------------------
# Trayectoria trapezoidal (acelera, va constante, frena)
# ---------------------------------------------------------------------------


class _Trajectory:
    """Va de x0 a x1. Empieza a v0 y termina a v_end (0 = parado)."""

    def __init__(self, x0, x1, v0, vmax, acc, v_end=0.0):
        self.x0 = x0
        self.d = x1 - x0
        self.s = 1 if self.d >= 0 else -1
        D = abs(self.d)
        vmax = abs(vmax)
        acc = max(abs(acc), 1e-6)
        v0 = _clamp(v0 * self.s, 0.0, vmax)
        ve = _clamp(abs(v_end), 0.0, vmax)
        if D < 1e-9:
            self.t1 = self.t2 = self.T = 0.0
            self.v0 = self.vp = self.ve = 0.0
            self.acc = acc
            self.dec = acc
            return
        dec = acc
        vp = vmax
        d_up = (vp * vp - v0 * v0) / (2 * acc)
        d_dn = (vp * vp - ve * ve) / (2 * dec)
        if d_up + d_dn > D:
            vp2 = (2 * acc * dec * D + dec * v0 * v0 + acc * ve * ve) / (acc + dec)
            vp = math.sqrt(max(vp2, 0.0))
            if vp < max(v0, ve):           # no da tiempo: rampa directa
                vp = max(v0, ve)
                if v0 > ve:
                    dec = max((v0 * v0 - ve * ve) / (2 * D), 1e-6)
                else:
                    acc = max((ve * ve - v0 * v0) / (2 * D), 1e-6)
            d_up = (vp * vp - v0 * v0) / (2 * acc)
            d_dn = (vp * vp - ve * ve) / (2 * dec)
        self.v0, self.vp, self.ve, self.acc, self.dec = v0, vp, ve, acc, dec
        self.t1 = (vp - v0) / acc
        d_cr = max(D - d_up - d_dn, 0.0)
        self.t2 = self.t1 + (d_cr / vp if vp > 1e-9 else 0.0)
        self.T = self.t2 + (vp - ve) / dec

    def at(self, t):
        """Posicion y velocidad en el segundo t."""
        if t <= 0:
            return self.x0, self.s * self.v0
        if t < self.t1:
            x = self.v0 * t + 0.5 * self.acc * t * t
            v = self.v0 + self.acc * t
        elif t < self.t2:
            x = self.v0 * self.t1 + 0.5 * self.acc * self.t1 * self.t1 + self.vp * (t - self.t1)
            v = self.vp
        elif t < self.T:
            x_c = self.v0 * self.t1 + 0.5 * self.acc * self.t1 * self.t1 + self.vp * (self.t2 - self.t1)
            u = t - self.t2
            x = x_c + self.vp * u - 0.5 * self.dec * u * u
            v = self.vp - self.dec * u
        else:
            return self.x0 + self.d + self.s * self.ve * (t - self.T), self.s * self.ve
        return self.x0 + self.s * x, self.s * v


# ---------------------------------------------------------------------------
# Motor
# ---------------------------------------------------------------------------

_MOTORS = []
_DRIVEBASES = []


class _Control:
    """motor.control: limites y ganancias (como en Pybricks)."""

    def __init__(self):
        self.max_speed = 1000.0      # grados/s   CALIBRAR con Motor.calibrate()
        self.acceleration = 2000.0   # grados/s^2
        self.duty_limit = 1.0        # 0..1 (esfuerzo maximo)
        self.kp = 0.012              # esfuerzo por grado de error   CALIBRAR
        self.ki = 0.04               # corrige el error que deja la zona muerta del motor
        self.kd = 0.0008             # esfuerzo por grado/s de error
        self.speed_tolerance = 50.0  # grados/s
        self.position_tolerance = 3.0  # grados
        self.settle_time = 500       # ms: si no entra en tolerancia, termina igual
        self.stall_speed = 20.0      # grados/s
        self.stall_time = 200        # ms

    def limits(self, speed=None, acceleration=None, torque=None):
        if speed is None and acceleration is None and torque is None:
            return (self.max_speed, self.acceleration, self.duty_limit * 100)
        if speed is not None:
            self.max_speed = abs(speed)
        if acceleration is not None:
            self.acceleration = abs(acceleration)
        if torque is not None:          # en el XRP se usa como % de esfuerzo
            self.duty_limit = _clamp(abs(torque) / 100.0, 0.05, 1.0)

    def pid(self, kp=None, ki=None, kd=None):
        if kp is None and ki is None and kd is None:
            return (self.kp, self.ki, self.kd)
        if kp is not None:
            self.kp = kp
        if ki is not None:
            self.ki = ki
        if kd is not None:
            self.kd = kd

    def target_tolerances(self, speed=None, position=None):
        if speed is None and position is None:
            return (self.speed_tolerance, self.position_tolerance)
        if speed is not None:
            self.speed_tolerance = abs(speed)
        if position is not None:
            self.position_tolerance = abs(position)

    def stall_tolerances(self, speed=None, time=None):
        if speed is None and time is None:
            return (self.stall_speed, self.stall_time)
        if speed is not None:
            self.stall_speed = abs(speed)
        if time is not None:
            self.stall_time = abs(time)


class Motor:
    def __init__(self, port, positive_direction=Direction.CLOCKWISE, gears=None, reset_angle=True):
        self.port = port
        self._dir = -1 if positive_direction == Direction.COUNTERCLOCKWISE else 1
        self._ratio = 1.0
        if gears:
            first = gears[0] if isinstance(gears[0], (list, tuple)) else gears
            r = 1.0
            for train in (gears if isinstance(gears[0], (list, tuple)) else [gears]):
                r *= train[-1] / train[0]
            self._ratio = r
        self.control = _Control()
        self._offset = 0.0
        self._mode = "coast"         # coast, brake, duty, track, external
        self._duty = 0.0
        self._traj = None
        self._t0 = 0
        self._speed_target = 0.0
        self._x_ref = 0.0
        self._v_ref = 0.0
        self._then = Stop.HOLD
        self._done = True
        self._stalled = False
        self._stall_since = None
        self._integral = 0.0
        self._last_angle = None
        self._last_t = None
        self._speed = 0.0
        self._owner = None            # DriveBase que lo controla
        self._effort = 0.0
        if reset_angle:
            self.reset_angle(0)
        else:
            self._offset = 0.0
        self._last_angle = self.angle()
        if self not in _MOTORS:
            _MOTORS.append(self)

    # ---- medidas ----
    def _raw(self):
        return self._dir * _hw().motor_angle(self.port) / self._ratio

    def angle(self):
        return self._raw() - self._offset

    def speed(self, window=None):
        return self._speed

    def load(self):
        return self._effort * 100.0

    def stalled(self):
        return self._stalled

    def done(self):
        return self._done

    def reset_angle(self, angle=0):
        raw = self._raw()
        delta = (raw - self._offset) - angle
        self._offset = raw - angle
        if self._mode == "track":
            self._x_ref -= delta
            if self._traj is not None:
                self._traj.x0 -= delta

    # ---- paradas ----
    def _release(self):
        if self._owner is not None:
            self._owner._release_motors()

    def stop(self):
        self._release()
        self._mode = "coast"
        self._done = True
        _hw().motor_coast(self.port)
        self._effort = 0.0

    def brake(self):
        self._release()
        self._mode = "brake"
        self._done = True
        _hw().motor_brake(self.port)
        self._effort = 0.0

    def hold(self):
        self._release()
        self._start_track(None, 0.0)
        self._x_ref = self.angle()
        self._done = True

    def _apply_then(self, then):
        if then == Stop.COAST or then == Stop.COAST_SMART:
            self._mode = "coast"
            _hw().motor_coast(self.port)
        elif then == Stop.BRAKE:
            self._mode = "brake"
            _hw().motor_brake(self.port)
        elif then == Stop.HOLD:
            self._traj = None
            self._speed_target = 0.0
            self._v_ref = 0.0
        # Stop.NONE: sigue en modo velocidad (ya lo deja asi el control)
        self._done = True

    # ---- movimientos ----
    def dc(self, duty):
        self._release()
        self._mode = "duty"
        self._duty = _clamp(duty / 100.0, -1.0, 1.0)
        self._done = True

    def _start_track(self, traj, speed_target, then=Stop.HOLD):
        if self._mode != "track":
            self._x_ref = self.angle()
            self._v_ref = self._speed
            self._integral = 0.0
        self._mode = "track"
        self._traj = traj
        self._t0 = _now()
        self._speed_target = speed_target
        self._then = then
        self._done = traj is None and speed_target == 0
        self._stalled = False
        self._stall_since = None

    def _limit_speed(self, speed):
        return _clamp(speed, -self.control.max_speed, self.control.max_speed)

    def run(self, speed):
        self._release()
        self._start_track(None, self._limit_speed(speed))
        self._done = False

    def track_target(self, target_angle):
        self._release()
        self._start_track(None, 0.0)
        self._x_ref = target_angle
        self._done = True

    def _move_to(self, speed, target, then):
        speed = abs(self._limit_speed(speed))
        x0 = self._x_ref if self._mode == "track" else self.angle()
        v0 = self._v_ref if self._mode == "track" else self._speed
        v_end = speed if then == Stop.NONE else 0.0
        traj = _Trajectory(x0, target, v0, speed, self.control.acceleration, v_end)
        self._start_track(traj, 0.0, then)
        self._x_ref = x0
        self._done = False

    async def _wait_done(self):
        try:
            while not self._done:
                await _sleep_ms(LOOP_MS)
        except asyncio.CancelledError:   # la tarea se cancelo: parar el motor
            self.stop()
            raise

    async def run_angle(self, speed, rotation_angle, then=Stop.HOLD, wait=True):
        self._release()
        if speed < 0:
            rotation_angle = -rotation_angle
        base = self._x_ref if self._mode == "track" and self._traj is not None else self.angle()
        self._move_to(speed, base + rotation_angle, then)
        if wait:
            await self._wait_done()

    async def run_target(self, speed, target_angle, then=Stop.HOLD, wait=True):
        self._release()
        self._move_to(speed, target_angle, then)
        if wait:
            await self._wait_done()

    async def run_time(self, speed, time, then=Stop.HOLD, wait=True):
        self._release()
        self.run(speed)
        t_end = _now() + time

        async def _timer():
            try:
                while _diff(t_end, _now()) > 0:
                    await _sleep_ms(LOOP_MS)
            except asyncio.CancelledError:
                self.stop()
                raise
            self._speed_target = 0.0
            self._then = then
            if then == Stop.HOLD:
                await self._settle()
            self._apply_then(then)

        if wait:
            await _timer()
        else:
            asyncio.create_task(_timer())

    async def _settle(self):
        t = _now()
        while abs(self._v_ref) > 1 and _diff(_now(), t) < 2000:
            await _sleep_ms(LOOP_MS)

    async def run_until_stalled(self, speed, then=Stop.COAST, duty_limit=None):
        self._release()
        old = self.control.duty_limit
        if duty_limit is not None:
            self.control.duty_limit = _clamp(abs(duty_limit) / 100.0, 0.05, 1.0)
        try:
            self.run(speed)
            await _sleep_ms(self.control.stall_time)
            while not self._stalled:
                await _sleep_ms(LOOP_MS)
        except asyncio.CancelledError:
            self.stop()
            self.control.duty_limit = old
            raise
        self.control.duty_limit = old
        angle = self.angle()
        if then == Stop.HOLD:
            self.hold()
        elif then == Stop.BRAKE:
            self.brake()
        else:
            self.stop()
        return angle

    async def calibrate(self):
        """Mide la velocidad maxima con esfuerzo 100 % (el robot debe estar levantado).

        Deja max_speed en el 90 % de lo medido. Si el motor casi no giro (menos de 100 grados/s:
        desconectado o bloqueado), no cambia max_speed. Devuelve la velocidad medida."""
        self.dc(100)
        await _sleep_ms(800)
        a0, t0 = self.angle(), _now()
        await _sleep_ms(500)
        v = abs(self.angle() - a0) / (_diff(_now(), t0) / 1000.0)
        self.stop()
        if v >= 100:                      # si no giro (sin cable, bloqueado), no cambia el limite
            self.control.max_speed = v * 0.9
        return v

    # ---- control (lo llama el bucle cada LOOP_MS) ----
    def _measure(self, now):
        a = self.angle()
        if self._last_t is not None:
            dt = _diff(now, self._last_t) / 1000.0
            if dt > 0:
                v = (a - self._last_angle) / dt
                self._speed = 0.6 * self._speed + 0.4 * v
        self._last_angle, self._last_t = a, now
        return a

    def _update(self, now, dt):
        a = self._measure(now)
        if self._mode == "coast" or self._mode == "brake":
            self._effort = 0.0
            return
        if self._mode == "duty":
            self._effort = self._duty
            _hw().motor_effort(self.port, self._dir * self._duty)
            return
        # modo track o external: seguir una referencia de posicion y velocidad
        if self._mode == "track":
            if self._traj is not None:
                t = _diff(now, self._t0) / 1000.0
                self._x_ref, self._v_ref = self._traj.at(t)
                if t >= self._traj.T:
                    if self._then == Stop.NONE:
                        self._speed_target = self._v_ref
                        self._traj = None
                        self._done = True
                    elif (abs(self._x_ref - a) <= self.control.position_tolerance and
                          abs(self._speed) <= self.control.speed_tolerance) or \
                            (t * 1000 >= self._traj.T * 1000 + self.control.settle_time and
                             abs(self._speed) <= self.control.speed_tolerance):
                        self._traj = None
                        self._apply_then(self._then)
                        if self._mode != "track":
                            self._effort = 0.0
                            return
            else:
                # velocidad: rampa hacia speed_target
                step = self.control.acceleration * dt
                dv = _clamp(self._speed_target - self._v_ref, -step, step)
                self._v_ref += dv
                self._x_ref += self._v_ref * dt
        holding = self._traj is None and self._speed_target == 0 or \
            (self._traj is not None and _diff(now, self._t0) / 1000.0 >= self._traj.T)
        self._effort = self._pid(a, dt, holding)
        self._check_stall(now)
        _hw().motor_effort(self.port, self._dir * self._effort)

    def _pid(self, a, dt, integrate=False):
        c = self.control
        err = self._x_ref - a
        if not integrate:
            self._integral *= 0.9          # se descarga mientras se mueve
        elif c.ki:
            self._integral = _clamp(self._integral + err * dt, -1.0 / c.ki, 1.0 / c.ki)
        u = self._v_ref / max(c.max_speed, 1.0) + c.kp * err + c.ki * self._integral \
            + c.kd * (self._v_ref - self._speed)
        return _clamp(u, -c.duty_limit, c.duty_limit)

    def _check_stall(self, now):
        c = self.control
        if abs(self._effort) >= c.duty_limit * 0.95 and abs(self._speed) < c.stall_speed:
            if self._stall_since is None:
                self._stall_since = now
            elif _diff(now, self._stall_since) >= c.stall_time:
                self._stalled = True
                # un movimiento bloqueado no debe colgar el programa
                if self._traj is not None and _diff(now, self._t0) / 1000.0 >= self._traj.T:
                    self._traj = None
                    self._apply_then(self._then if self._then != Stop.HOLD else Stop.COAST)
        else:
            self._stall_since = None
            self._stalled = False


# ---------------------------------------------------------------------------
# DriveBase
# ---------------------------------------------------------------------------


class DriveBase:
    def __init__(self, left_motor, right_motor, wheel_diameter, axle_track):
        self.left = left_motor
        self.right = right_motor
        self.wheel_diameter = wheel_diameter
        self.axle_track = axle_track
        self._deg_per_mm = 360.0 / (math.pi * wheel_diameter)
        self._settings = [200.0, 750.0, 150.0, 750.0]   # mm/s, mm/s2, grados/s, grados/s2
        self._gyro = False
        self._hub = None
        self._d_off = 0.0
        self._h_off = 0.0
        self._gyro_off = 0.0
        self._active = False
        self._traj = None
        self._D = 0.0
        self._H = 0.0
        self._d0 = 0.0
        self._h0 = 0.0
        self._d_ref = 0.0
        self._h_ref = 0.0
        self._vd_ref = 0.0
        self._vh_ref = 0.0
        self._vd_target = 0.0
        self._vh_target = 0.0
        self._then = Stop.HOLD
        self._done = True
        self._t0 = 0
        self._speed_d = 0.0
        self._speed_h = 0.0
        if self not in _DRIVEBASES:
            _DRIVEBASES.append(self)

    # ---- medidas ----
    def _enc_d(self):
        return (self.left.angle() + self.right.angle()) / 2.0 / self._deg_per_mm

    def _enc_h(self):
        dl = self.left.angle() / self._deg_per_mm
        dr = self.right.angle() / self._deg_per_mm
        return (dl - dr) / self.axle_track * 180.0 / math.pi

    def _gyro_h(self):
        return HEADING_SIGN * GYRO_SCALE * _hw().imu_yaw()

    def distance(self):
        return self._enc_d() - self._d_off

    def angle(self):
        if self._gyro:
            return self._gyro_h() - self._gyro_off
        return self._enc_h() - self._h_off

    def state(self):
        return (self.distance(), self._speed_d, self.angle(), self._speed_h)

    def reset(self, distance=0, angle=0):
        self.stop()          # como Pybricks 3.6: reset detiene la base
        self._d_off = self._enc_d() - distance
        self._h_off = self._enc_h() - angle
        # Solo toca el giroscopio si se esta usando: la primera vez, XRPLib lo crea y lo calibra
        # (~1 s sin poder hacer nada mas), y no hay por que esperar eso si no se usa.
        if self._gyro:
            self._gyro_off = self._gyro_h() - angle

    def settings(self, straight_speed=None, straight_acceleration=None, turn_rate=None, turn_acceleration=None):
        vals = [straight_speed, straight_acceleration, turn_rate, turn_acceleration]
        if all(v is None for v in vals):
            return tuple(self._settings)
        for i, v in enumerate(vals):
            if v is not None:
                self._settings[i] = abs(v)

    def use_gyro(self, use_gyro):
        # el angulo sigue siendo continuo al cambiar de modo
        current = self.angle()
        self._gyro = bool(use_gyro)
        if self._gyro:
            self._gyro_off = self._gyro_h() - current    # aqui se crea y calibra el giroscopio (~1 s, robot quieto)
        self._h_off = self._enc_h() - current
        if self._active:
            self._h_ref = self._h_meas()

    def done(self):
        return self._done

    def stalled(self):
        return self.left.stalled() or self.right.stalled()

    # ---- control de los motores ----
    def _take_motors(self):
        for m in (self.left, self.right):
            m._owner = self
            m._mode = "external"
            m._traj = None
            m._done = True
        if not self._active:
            self._active = True
            self._sync_refs_from_measure()
            self._vd_ref = self._speed_d
            self._vh_ref = self._speed_h

    def _sync_refs_from_measure(self):
        self._d_ref = self._enc_d()
        self._h_ref = self._heading_for_control()

    def _heading_for_control(self):
        # rumbo de control: encoders, corregidos con el gyro si esta activo
        return self._h_meas()

    def _release_motors(self):
        if self._active:
            self._active = False
            self._traj = None
            self._done = True
            for m in (self.left, self.right):
                m._owner = None
                if m._mode == "external":
                    m._mode = "coast"

    def _set_mode_stop(self, kind):
        self._release_motors()
        for m in (self.left, self.right):
            if kind == Stop.BRAKE:
                m.brake()
            elif kind == Stop.HOLD:
                m.hold()
            else:
                m.stop()

    def stop(self):
        self._set_mode_stop(Stop.COAST)

    def brake(self):
        self._set_mode_stop(Stop.BRAKE)

    def hold(self):
        self._set_mode_stop(Stop.HOLD)

    def drive(self, speed, turn_rate):
        self._take_motors()
        self._traj = None
        s = self._settings
        self._vd_target = _clamp(speed, -self._max_mm_s(), self._max_mm_s())
        self._vh_target = turn_rate
        self._done = False

    def _max_mm_s(self):
        return min(self.left.control.max_speed, self.right.control.max_speed) / self._deg_per_mm

    def _start_move(self, D, H, then):
        """Mueve D mm y gira H grados a la vez, con un solo perfil s de 0 a 1."""
        self._take_motors()
        s = self._settings
        vd = min(s[0], self._max_mm_s())
        cands_v = []
        cands_a = []
        if abs(D) > 1e-6:
            cands_v.append(vd / abs(D))
            cands_a.append(s[1] / abs(D))
        if abs(H) > 1e-6:
            cands_v.append(s[2] / abs(H))
            cands_a.append(s[3] / abs(H))
        self._D, self._H = D, H
        self._d0, self._h0 = self._d_ref, self._h_ref
        self._then = then
        self._t0 = _now()
        if not cands_v:
            self._traj = None
            self._vd_target = self._vh_target = 0.0
            self._done = True
            return
        vmax = min(cands_v)
        acc = min(cands_a)
        # velocidad inicial proyectada sobre el nuevo movimiento
        if abs(D) > 1e-6:
            v0 = self._vd_ref / D
        else:
            v0 = self._vh_ref / H
        v_end = vmax if then == Stop.NONE else 0.0
        self._traj = _Trajectory(0.0, 1.0, max(v0, 0.0), vmax, acc, v_end)
        self._done = False

    async def _wait_done(self):
        try:
            while not self._done:
                await _sleep_ms(LOOP_MS)
        except asyncio.CancelledError:
            self.stop()
            raise

    def _target_heading_change(self, angle):
        return angle

    async def straight(self, distance, then=Stop.HOLD, wait=True):
        self._start_move(distance, 0.0, then)
        if wait:
            await self._wait_done()

    async def turn(self, angle, then=Stop.HOLD, wait=True, absolute=False):
        if absolute:
            angle = angle - self._heading_now()
        self._start_move(0.0, angle, then)
        if wait:
            await self._wait_done()

    async def arc(self, radius, angle=None, distance=None, then=Stop.HOLD, wait=True):
        """Radio positivo: circulo a la derecha. Angulo o distancia positivos: hacia adelante."""
        if (angle is None) == (distance is None):
            raise ValueError("Usa angle o distance, no los dos")
        r = abs(radius)
        if angle is None:
            D = distance
            angle = math.degrees(distance / r) if r else 0.0
        else:
            D = r * math.radians(angle)
        H = angle if radius >= 0 else -angle
        self._start_move(D, H, then)
        if wait:
            await self._wait_done()

    async def curve(self, radius, angle, then=Stop.HOLD, wait=True):
        await self.arc(radius, angle=angle, then=then, wait=wait)

    def _heading_now(self):
        """Rumbo actual en las coordenadas de angle(), usando la referencia si esta en marcha."""
        # _h_meas() == angle() + _h_off, con y sin gyro
        if self._active:
            return self._h_ref - self._h_off
        return self.angle()

    async def move_by(self, dx, dy, then=Stop.HOLD):
        heading = -math.degrees(math.atan2(dy, dx))      # eje Y a la izquierda; giro a la derecha positivo
        await self.turn(heading, then=Stop.HOLD, absolute=True)
        await self.straight(math.sqrt(dx * dx + dy * dy), then=then)

    # ---- bucle de control ----
    def _update(self, now, dt):
        # medir velocidades
        d = self._enc_d()
        h = self.angle()
        if hasattr(self, "_last_d"):
            if dt > 0:
                self._speed_d = 0.6 * self._speed_d + 0.4 * (d - self._last_d) / dt
                self._speed_h = 0.6 * self._speed_h + 0.4 * (h - self._last_h) / dt
        self._last_d, self._last_h = d, h
        if not self._active:
            return
        s = self._settings
        if self._traj is not None:
            t = _diff(now, self._t0) / 1000.0
            sv, sdot = self._traj.at(t)
            self._d_ref = self._d0 + self._D * sv
            self._h_ref = self._h0 + self._H * sv
            self._vd_ref = self._D * sdot
            self._vh_ref = self._H * sdot
            if t >= self._traj.T:
                if self._then == Stop.NONE:
                    self._traj = None
                    self._vd_target, self._vh_target = self._vd_ref, self._vh_ref
                    self._done = True
                elif self._on_target() or (t >= self._traj.T + 0.5 and
                                           abs(self._speed_d) < 30 and abs(self._speed_h) < 20):
                    self._traj = None
                    self._vd_ref = self._vh_ref = 0.0
                    self._vd_target = self._vh_target = 0.0
                    self._done = True
                    if self._then in (Stop.COAST, Stop.COAST_SMART, Stop.BRAKE):
                        self._set_mode_stop(self._then)
                        return
                elif self.stalled():
                    self._traj = None
                    self._done = True
                    self._set_mode_stop(Stop.COAST)
                    return
        else:
            step_d = s[1] * dt
            step_h = s[3] * dt
            self._vd_ref += _clamp(self._vd_target - self._vd_ref, -step_d, step_d)
            self._vh_ref += _clamp(self._vh_target - self._vh_ref, -step_h, step_h)
            self._d_ref += self._vd_ref * dt
            self._h_ref += self._vh_ref * dt
        self._drive_wheels(dt)

    def _heading_error_offset(self):
        """Con gyro: diferencia entre el rumbo de encoders y el del gyro."""
        if not self._gyro:
            return 0.0
        return (self._enc_h() - self._h_off) - (self._gyro_h() - self._gyro_off)

    def _on_target(self):
        tol_mm = 5.0 / self._deg_per_mm * 2      # unos milimetros
        tol_deg = 2.0
        d_err = abs(self._d_ref - self._enc_d())
        h_err = abs(self._h_ref - self._h_meas())
        slow = abs(self._speed_d) < 30 and abs(self._speed_h) < 20
        return d_err <= max(tol_mm, 2.0) and h_err <= tol_deg and slow

    def _h_meas(self):
        # rumbo medido en las mismas coordenadas que _h_ref (encoders, corregido con gyro)
        return self._enc_h() - self._heading_error_offset()

    def _drive_wheels(self, dt):
        # rumbo de referencia en coordenadas de encoder (corrige el patinaje si hay gyro)
        h_ref_enc = self._h_ref + self._heading_error_offset()
        half = math.radians(h_ref_enc) * self.axle_track / 2.0
        vhalf = math.radians(self._vh_ref) * self.axle_track / 2.0
        xl = (self._d_ref + half) * self._deg_per_mm
        xr = (self._d_ref - half) * self._deg_per_mm
        vl = (self._vd_ref + vhalf) * self._deg_per_mm
        vr = (self._vd_ref - vhalf) * self._deg_per_mm
        for m, x, v in ((self.left, xl, vl), (self.right, xr, vr)):
            m._x_ref = x
            m._v_ref = v
            a = m.angle()
            holding = self._traj is None and self._vd_target == 0 and self._vh_target == 0 \
                and abs(self._vd_ref) < 1 and abs(self._vh_ref) < 1
            m._effort = m._pid(a, dt, holding)
            m._check_stall(_now())
            _hw().motor_effort(m.port, m._dir * m._effort)


# ---------------------------------------------------------------------------
# Sensores y hub
# ---------------------------------------------------------------------------


class UltrasonicSensor:
    def __init__(self, port=None):
        self.port = port

    def distance(self):
        return _hw().distance_mm()


class LightSensor:
    """Sensor de linea (reflectancia) del XRP. reflection(): 0 negro .. 100 blanco."""

    def __init__(self, side=Side.LEFT):
        self.side = side

    def reflection(self):
        return _hw().reflection(self.side)


_IMUS = []


class _IMU:
    def __init__(self):
        self._off = 0.0
        self._used = False          # el giroscopio solo se crea (y calibra) cuando alguien lo usa
        _IMUS.append(self)

    def heading(self):
        self._used = True
        return HEADING_SIGN * GYRO_SCALE * _hw().imu_yaw() - self._off

    def reset_heading(self, angle=0):
        self._used = True
        self._off = HEADING_SIGN * GYRO_SCALE * _hw().imu_yaw() - angle


_BTN_HOLD = [0]     # > 0: el programa esta usando el boton (wait_for_press), no debe detenerlo


class _Buttons:
    def pressed(self):
        return {Button.CENTER} if _hw().button() else set()

    async def wait_for_press(self):
        """Espera a que se pulse y se suelte el boton del XRP (por ejemplo, para empezar).

        Mientras espera, el boton no detiene el programa. Si el boton ya estaba pulsado,
        primero espera a que lo suelten."""
        await _wait_button_press()


async def _wait_button_press():
    hw = _hw()
    _BTN_HOLD[0] += 1
    try:
        while hw.button():
            await _sleep_ms(10)
        while not hw.button():
            await _sleep_ms(10)
        await _sleep_ms(30)               # antirrebote
        while hw.button():
            await _sleep_ms(10)
        await _sleep_ms(30)
    finally:
        _BTN_HOLD[0] -= 1


class _Light:
    def on(self, color=Color.WHITE):
        _hw().rgb(*color)

    def off(self):
        _hw().rgb(0, 0, 0)


class _Speaker:
    async def beep(self, frequency=500, duration=100):
        _hw().tone(frequency)
        try:
            await _sleep_ms(duration)
        finally:
            _hw().tone(0)


class _Battery:
    def voltage(self):
        return _hw().battery_mv()


class _System:
    def __init__(self):
        self.stop_button = Button.CENTER

    def set_stop_button(self, button):
        self.stop_button = button


_SYSTEM = _System()


class XRPHub:
    def __init__(self):
        self.imu = _IMU()
        self.buttons = _Buttons()
        self.light = _Light()
        self.speaker = _Speaker()
        self.battery = _Battery()
        self.system = _SYSTEM


class StopWatch:
    def __init__(self):
        self._start = _now()
        self._paused_at = None

    def time(self):
        end = self._paused_at if self._paused_at is not None else _now()
        return _diff(end, self._start)

    def pause(self):
        if self._paused_at is None:
            self._paused_at = _now()

    def resume(self):
        if self._paused_at is not None:
            self._start += _diff(_now(), self._paused_at)
            self._paused_at = None

    def reset(self):
        self._start = _now()
        if self._paused_at is not None:
            self._paused_at = self._start


# ---------------------------------------------------------------------------
# wait, multitask, run_task
# ---------------------------------------------------------------------------


async def wait(time):
    await _sleep_ms(time)


async def multitask(*tasks, race=False):
    """Corre varias tareas a la vez. race=True: termina con la primera y cancela el resto."""
    n = len(tasks)
    results = [None] * n
    finished = [False] * n
    errors = []
    ev = asyncio.Event()

    async def runner(i, coro):
        try:
            results[i] = await coro
        except asyncio.CancelledError:
            raise
        except Exception as e:
            errors.append(e)
        finished[i] = True
        ev.set()

    running = [asyncio.create_task(runner(i, c)) for i, c in enumerate(tasks)]
    try:
        while True:
            if errors:
                break
            if race and any(finished):
                break
            if all(finished):
                break
            await ev.wait()
            ev.clear()
    finally:
        for i, t in enumerate(running):
            if not finished[i]:
                t.cancel()
        for i, t in enumerate(running):
            if not finished[i]:
                try:
                    await t
                except BaseException:
                    pass
    if errors:
        raise errors[0]
    return results


class _StopProgram(Exception):
    pass


def stop_program():
    raise SystemExit


def _stop_everything():
    for db in _DRIVEBASES:
        db._release_motors()
    for m in _MOTORS:
        try:
            m._mode = "coast"
            m._done = True
            _hw().motor_coast(m.port)
        except Exception:
            pass
    try:
        _hw().tone(0)
    except Exception:
        pass


_CTL_ERRORS = [0]


async def _control_loop():
    last = _now()
    while True:
        await _sleep_ms(LOOP_MS)
        now = _now()
        dt = _diff(now, last) / 1000.0
        last = now
        if dt <= 0:
            continue
        try:
            for db in _DRIVEBASES:
                db._update(now, dt)
            for m in _MOTORS:
                if m._mode != "external":
                    m._update(now, dt)
                else:
                    m._measure(now)
        except Exception as e:
            # un error aqui no debe matar el control (los movimientos se quedarian esperando para siempre)
            if _CTL_ERRORS[0] < 3:
                print("[control] error en el control de motores:")
                _print_error(e)
            _CTL_ERRORS[0] += 1
            _stop_everything()


async def _stop_button_watch(main_task, stopped_flag=None):
    hw = _hw()
    while hw.button():                 # esperar a que suelten el boton de inicio
        await _sleep_ms(20)
    prev = False
    while True:
        await _sleep_ms(20)
        now = hw.button()
        # detiene solo con una pulsacion NUEVA, y no mientras el programa espera el boton
        if now and not prev and not _BTN_HOLD[0] and _SYSTEM.stop_button is not None:
            if stopped_flag is not None:
                stopped_flag.append(1)
            main_task.cancel()
            return
        prev = now


def run_task(coro):
    """Corre el programa principal. El boton del XRP lo detiene (como el boton central del hub)."""

    _BTN_HOLD[0] = 0

    async def _main():
        ctl = asyncio.create_task(_control_loop())
        main_task = asyncio.create_task(coro)
        btn = asyncio.create_task(_stop_button_watch(main_task))
        try:
            return await main_task
        except asyncio.CancelledError:
            return None
        finally:
            btn.cancel()
            ctl.cancel()
            _stop_everything()

    try:
        return asyncio.run(_main())
    finally:
        _stop_everything()


def _print_error(e):
    try:
        import sys
        sys.print_exception(e)            # MicroPython
    except AttributeError:
        import traceback
        traceback.print_exception(type(e), e, e.__traceback__)


def _set_led(on):
    try:
        _hw().led(on)
    except Exception:
        pass


def _reset_for_new_run():
    for db in _DRIVEBASES:
        db.reset(0, 0)
    for imu in _IMUS:
        if imu._used:                 # no crear ni calibrar un giroscopio que el programa no usa
            imu.reset_heading(0)


def run_with_button(main, led=True, verbose=True):
    """Programa controlado con el boton del XRP (es lo que usan los bloques por defecto).

        run_with_button(main)       # main es la funcion async, SIN parentesis

    - Pulsa el boton para EMPEZAR el programa.
    - Pulsalo otra vez para DETENERLO (los motores quedan sueltos).
    - Pulsalo de nuevo para ejecutar el programa OTRA VEZ, desde el principio.
    - Tambien vuelve a esperar el boton cuando el programa termina solo.
    Mientras espera, el LED de la placa queda encendido. Cada vez que empieza, la distancia y el
    angulo de las bases de traccion y el rumbo del giroscopio vuelven a 0; los angulos de los motores
    y las variables globales no se reinician.
    Un error en el programa se imprime y vuelve a esperar el boton. 'stop program' (SystemExit)
    termina todo.
    verbose=True imprime en el Shell que esta esperando, que empezo y que se detuvo."""

    def say(text):
        if verbose:
            print("[boton] " + text)

    async def _supervisor():
        ctl = asyncio.create_task(_control_loop())
        runs = 0
        try:
            while True:
                _BTN_HOLD[0] = 0
                if led:
                    _set_led(True)            # LED encendido = listo, esperando el boton
                say("Esperando el boton del XRP para empezar...")
                await _wait_button_press()
                if led:
                    _set_led(False)
                runs += 1
                say("Programa iniciado (vez %d). Pulsa el boton para detenerlo." % runs)
                stopped = []
                btn = None
                try:
                    _reset_for_new_run()
                    main_task = asyncio.create_task(main())
                    btn = asyncio.create_task(_stop_button_watch(main_task, stopped))
                    await main_task
                    say("El programa termino.")
                except asyncio.CancelledError:
                    if not stopped:
                        raise                 # cancelado desde fuera: terminar
                    say("Programa detenido con el boton.")
                except SystemExit:
                    raise
                except Exception as e:
                    _print_error(e)
                finally:
                    if btn is not None:
                        btn.cancel()
                    _stop_everything()
                hw = _hw()
                while hw.button():            # que el boton de parada no cuente como pulsacion de inicio
                    await _sleep_ms(10)
                await _sleep_ms(30)
        finally:
            ctl.cancel()
            _stop_everything()
            if led:
                _set_led(False)

    _BTN_HOLD[0] = 0
    try:
        return asyncio.run(_supervisor())
    finally:
        _stop_everything()
