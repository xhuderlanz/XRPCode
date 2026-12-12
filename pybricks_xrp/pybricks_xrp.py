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
import gc as _gc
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
    S1 = "S1"   # servos (el XRP Beta solo tiene S1 y S2)
    S2 = "S2"
    S3 = "S3"
    S4 = "S4"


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
INTEGRATE_MOVING = False  # True: la parte integral del control tambien actua mientras el motor se mueve (no solo al sujetar)
PWM_FREQ = None         # Hz del PWM de los motores. None = el de XRPLib (50 Hz). Probar 1000-2000 si el movimiento es a golpes
LOG_CONTROL = False    # True: guarda las primeras LOG_MAX vueltas del control en pybricks_xrp._CTL_LOG (diagnostico)
LOG_MAX = 600
INTEGRAL_MAX = 0.2      # esfuerzo maximo que puede aportar la parte integral del control (0 a 1)
HOLD_TOLERANCE = 5.0    # grados de rueda: la base de traccion parada con hold no corrige un error menor.
                        # Evita el zumbido y el tiron al vencer la friccion; 0 = corregir siempre (como antes)
SETTLE_EFFORT = 0.06    # ajuste final de la base de traccion: esfuerzo con que empieza a empujar la rueda que
                        # quedo corrida (los motores TT necesitan 5-8 % para moverse). 0 = sin ajuste final
SETTLE_RAMP = 0.4       # cuanto sube ese esfuerzo por segundo mientras la rueda no se mueve
SETTLE_TOL = 1.0        # grados de rueda: dentro de esto la rueda ya esta en su sitio (1 grado de rueda ~ 0,4 de giro)
SETTLE_TIME = 0.4       # s maximos de ajuste final; despues el movimiento termina igual
CHAIN_TOL = 5.0         # grados de rueda: en una recta, con las dos ruedas a menos de esto del final, el programa ya sigue con el
                        # movimiento siguiente, sin esperar el ajuste final (0 = esperarlo siempre)
CHAIN_SPEED = 100.0     # grados/s de rueda: y girando mas despacio que esto
FOLLOW_LAG = 0.04   # s: las ruedas van ese tiempo detras de su referencia; follow_line empieza a frenar antes
MOTOR_VOLTAGE = 6.0    # voltios a los que se calibra el esfuerzo; con una bateria de mas voltios se reduce (None = apagado)
XRP_COUNTS_PER_REV = 585.0   # cuentas por vuelta del motor del XRP que XRPLib supone (12 x 48.75)
SERVO_SPEED = 400.0     # grados/s que tarda un servo comun (para esperar cuando salta de golpe)
SERVO_FIRST_MS = 500    # espera del primer movimiento de un servo (no se sabe de donde viene)
HEADING_KP = 0.03       # esfuerzo por grado de error de rumbo (solo con giroscopio y en rectas). 0 = apagado
HEADING_KI = 0.3        # esfuerzo por grado y segundo: corrige que una rueda tire mas que la otra
HEADING_I_MAX = 0.1     # lo maximo que aporta la parte integral
GYRO_LAG = 0.007        # s que el rumbo del giroscopio va atrasado respecto a los encoders (medido en el XRP)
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
        self._vscale = 1.0
        self._imu = None
        self._range = None
        self._refl = None
        self._buzzer = None
        self._servos = None

    def _m(self, port):
        m = self._motors.get(port)
        if m is None:
            m = self._EncodedMotor.get_default_encoded_motor(port)
            self._motors[port] = m
            self._apply_pwm(m)
        return m

    def _apply_pwm(self, m):
        """XRPLib deja el PWM de los motores en 50 Hz: a poca potencia, el motor recibe pulsos
        separados 20 ms. Con PWM_FREQ se sube la frecuencia."""
        if not PWM_FREQ:
            return
        mot = getattr(m, "_motor", None)
        for name in ("_in1ForwardPin", "_in2BackwardPin", "_in2SpeedPin"):
            pin = getattr(mot, name, None)
            if pin is not None and hasattr(pin, "freq"):
                try:
                    pin.freq(int(PWM_FREQ))
                except Exception:
                    pass

    def apply_pwm_all(self):
        for m in self._motors.values():
            self._apply_pwm(m)

    def now_ms(self):
        return time.ticks_ms()

    def now_us(self):
        return time.ticks_us()

    def motor_angle(self, port):
        return self._m(port).get_position() * 360.0

    def refresh_voltage(self):
        """Mide la bateria y ajusta el esfuerzo maximo. Devuelve (voltios, factor)."""
        try:
            v = sum(self._board.get_battery_voltage() for _ in range(8)) / 8
        except Exception:
            return 0.0, self._vscale
        self._vscale = _voltage_scale(v)
        return v, self._vscale

    def motor_effort(self, port, effort):
        self._m(port).set_effort(effort * self._vscale)

    def motor_brake(self, port):
        self._m(port).brake()

    def motor_coast(self, port):
        self._m(port).coast()

    def imu_yaw(self):
        if self._imu is None:
            from XRPLib.imu import IMU
            self._imu = IMU.get_default_imu()
            _imu_real_dt(self._imu)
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
        # XRPLib repite la ultima medida si tiene menos de 3 ms, pero su reloj (ticks_us) da la vuelta: tras
        # ~9 minutos sin usar el sensor la diferencia sale negativa y repetia la medida vieja durante otros
        # ~9 minutos (medido: 646 mm fijos con el robot en movimiento). cms = 0 le obliga a medir.
        r = self._range
        if r.cms and time.ticks_diff(time.ticks_us(), r.last_echo_time) < 0:
            r.cms = 0
        return r.distance() * 10.0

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

    def servo_angle(self, index, degrees):
        """degrees None: suelta el servo (sin fuerza)."""
        if self._servos is None:
            self._servos = {}
        sv = self._servos.get(index)
        if sv is None:
            from XRPLib.servo import Servo as _XServo
            sv = _XServo.get_default_servo(index)
            if isinstance(sv, Exception):       # XRPLib devuelve (no lanza) la excepcion
                raise ValueError("Este XRP no tiene el servo S%d" % index)
            self._servos[index] = sv
        if degrees is None:
            sv.free()
        else:
            sv.set_angle(degrees)

    def battery_mv(self):
        # Algunas versiones de XRPLib no tienen get_battery_voltage(): entonces devuelve 0 (sin medida)
        try:
            return self._board.get_battery_voltage() * 1000.0
        except AttributeError:
            return 0.0


def set_pwm_frequency(hz):
    """Cambia el PWM de los motores (Hz). None vuelve al de XRPLib (reinicia el robot para restaurar 50 Hz)."""
    global PWM_FREQ
    PWM_FREQ = hz
    f = getattr(_hw(), "apply_pwm_all", None)
    if f:
        f()


def _voltage_scale(volts):
    """Factor del esfuerzo para que los motores reciban como maximo MOTOR_VOLTAGE equivalentes.
    Con 4 pilas AA (6 V o menos) no cambia; recien puestas (~6.4 V) baja a ~94 %; con 2 baterias 18650 (8.4 V llenas) baja a ~71 %."""
    if not MOTOR_VOLTAGE or not volts or volts < 1.0:
        return 1.0
    return min(1.0, MOTOR_VOLTAGE / volts)


def _imu_real_dt(imu):
    """XRPLib suma velocidad / frecuencia en cada tick del timer del giroscopio, como si el tick nunca
    llegara tarde. Si algo frena el programa un momento (por ejemplo, liberar memoria), se pierden
    ticks y con ellos el giro que hizo el robot en ese rato. Aqui se integra con el tiempo real
    entre ticks. imu.pb_lost_ms acumula el tiempo que XRPLib habria perdido (para diagnostico)."""
    from machine import disable_irq, enable_irq
    us = time.ticks_us
    last = [us()]
    prev = [0.0, 0.0, 0.0]               # velocidades de la lectura anterior
    imu.pb_lost_ms = 0.0
    imu.pb_late_log = []                 # (ms, cuanto tardo el tick en ms), solo los muy tarde

    def update():
        now = us()
        dt = time.ticks_diff(now, last[0]) / 1000000.0
        last[0] = now
        nominal = 1.0 / imu.timer_frequency
        if dt <= 0 or dt > 0.5:          # despues de calibrar (timer parado ~1 s) o un salto raro
            dt = nominal
        elif dt > 1.5 * nominal:
            imu.pb_lost_ms += (dt - nominal) * 1000
            if dt > 0.02 and len(imu.pb_late_log) < 60:
                imu.pb_late_log.append((time.ticks_ms(), int(dt * 1000)))
        r = imu.get_gyro_rates()
        # trapecio: en un hueco largo se usa el promedio de la velocidad de antes y la de ahora
        dp = (prev[0] + r[0]) / 2000 * dt
        dr = (prev[1] + r[1]) / 2000 * dt
        dy = (prev[2] + r[2]) / 2000 * dt
        prev[0], prev[1], prev[2] = r[0], r[1], r[2]
        state = disable_irq()
        imu.running_pitch += dp
        imu.running_roll += dr
        imu.running_yaw += dy
        enable_irq(state)

    imu._update_imu_readings = update    # el timer llama a self._update_imu_readings() en cada tick
    _imu_fifo(imu)


GYRO_FIFO = True        # el giroscopio guarda sus lecturas en su memoria (FIFO): no se pierde giro aunque el programa se congele
GYRO_READ_HZ = 104      # veces por segundo que se vacia la FIFO (el sensor mide a 208 Hz igual)


def _imu_fifo(imu):
    """El LSM6DSO puede guardar sus lecturas en una memoria propia (FIFO, ~2 s a 208 Hz). Asi, aunque el
    programa se congele (la recoleccion de memoria tarda ~130-160 ms en el XRP), al volver se suman
    TODAS las lecturas de ese rato, cada una con su tiempo exacto. Medido sin FIFO: una pausa de 161 ms
    a mitad de un giro dejo el rumbo ~9 grados mal.
    Ademas permite leer menos veces: XRPLib lee el sensor 208 veces por segundo y cada lectura tarda
    ~0,9 ms en el XRP (~20 % del procesador). Aqui se vacia la FIFO GYRO_READ_HZ veces por segundo.
    Ojo: nada de import dentro de update(): en el XRP un import tarda ~6 ms (medido)."""
    if not GYRO_FIFO:
        return
    try:
        from machine import disable_irq, enable_irq
        i2c, addr = imu.i2c, imu.addr
        imu._setreg(0x0A, 0x00)          # FIFO_CTRL4: bypass (vacia la FIFO)
        imu._setreg(0x09, 0x50)          # FIFO_CTRL3: giroscopio a 208 Hz, acelerometro fuera
        imu._setreg(0x0A, 0x06)          # FIFO_CTRL4: modo continuo
        ff = imu._getreg(0x63)           # INTERNAL_FREQ_FINE: desvio del reloj interno del sensor
        ff = ff - 256 if ff > 127 else ff
        dt_s = 32.0 / (6667.0 * (1.0 + 0.0015 * ff))     # tiempo entre muestras a "208 Hz" (~4,8 ms)
        import XRPLib.imu as _m
        k = _m.LSM_MDPS_PER_LSB_125DPS / 1000.0
    except Exception as e:
        print("[giroscopio] sin FIFO:", e)
        return
    st = bytearray(2)
    smp = bytearray(7)
    us = time.ticks_us
    ms = time.ticks_ms
    diff = time.ticks_diff
    last = [us()]
    late = imu.pb_late_log
    imu.pb_fifo_dt = dt_s
    imu.pb_fifo_max = 0                  # el mayor numero de muestras leidas de una vez (diagnostico)

    def update():
        now = us()
        gap = diff(now, last[0])
        last[0] = now
        if gap > 30000 and len(late) < 60:
            late.append((ms(), gap // 1000))
        i2c.readfrom_mem_into(addr, 0x3A, st)          # FIFO_STATUS1/2: muestras guardadas
        n = st[0] | ((st[1] & 0x03) << 8)
        if n == 0:
            return
        if n > imu.pb_fifo_max:
            imu.pb_fifo_max = n
        sx = sy = sz = c = 0
        for _ in range(n):
            i2c.readfrom_mem_into(addr, 0x78, smp)     # etiqueta + X, Y, Z
            if (smp[0] >> 3) != 0x01:                  # 0x01 = giroscopio
                continue
            x = smp[1] | (smp[2] << 8)
            y = smp[3] | (smp[4] << 8)
            z = smp[5] | (smp[6] << 8)
            sx += x - 65536 if x > 32767 else x
            sy += y - 65536 if y > 32767 else y
            sz += z - 65536 if z > 32767 else z
            c += 1
        f = k * imu._gyro_scale_factor * dt_s
        off = imu.gyro_offsets
        g = c * dt_s / 1000.0
        dp = sx * f - off[0] * g
        dr = sy * f - off[1] * g
        dy = sz * f - off[2] * g
        state = disable_irq()
        imu.running_pitch += dp
        imu.running_roll += dr
        imu.running_yaw += dy
        enable_irq(state)

    def start():
        imu.update_timer.init(freq=GYRO_READ_HZ, callback=lambda t: update())

    imu._update_imu_readings = update
    imu._start_timer = start             # calibrate() de XRPLib vuelve a arrancar el timer con esta
    start()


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
    del _CTL_LOG[:]
    _BTN_HOLD[0] = 0


def _now():
    return _hw().now_ms()


def _diff(a, b):
    try:
        return time.ticks_diff(a, b)
    except AttributeError:
        return a - b


def _add_ms(t, ms):
    try:
        return time.ticks_add(t, ms)
    except AttributeError:
        return t + ms


LATE_S = 0.05           # una vuelta del control mas lenta que esto pausa las trayectorias (ver _control_loop)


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

    def __init__(self, x0, x1, v0, vmax, acc, v_end=0.0, dec=None):
        """acc: aceleracion al arrancar; dec: al frenar (None = igual que acc)."""
        self.x0 = x0
        self.d = x1 - x0
        self.s = 1 if self.d >= 0 else -1
        D = abs(self.d)
        vmax = abs(vmax)
        acc = max(abs(acc), 1e-6)
        dec = acc if dec is None else max(abs(dec), 1e-6)
        v0 = _clamp(v0 * self.s, 0.0, vmax)
        ve = _clamp(abs(v_end), 0.0, vmax)
        if D < 1e-9:
            self.t1 = self.t2 = self.T = 0.0
            self.v0 = self.vp = self.ve = 0.0
            self.acc = acc
            self.dec = dec
            return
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
        self.kd = 0.0016             # esfuerzo por grado/s de error (medido en un XRP con TT: con 0.0008 el giro iba a pasos)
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
    def __init__(self, port, positive_direction=Direction.CLOCKWISE, gears=None, reset_angle=True,
                 counts_per_rev=None, reverse_encoder=False):
        """counts_per_rev: cuentas del encoder por vuelta del eje de salida. Solo para motores
        distintos al del XRP (que da 585). Se mide girando la rueda una vuelta a mano.
        reverse_encoder: pon True si el encoder cuenta hacia abajo cuando el motor gira hacia
        adelante (el control se desbocaria)."""
        self.port = port
        # XRPLib convierte las cuentas a vueltas suponiendo 585 por vuelta; aqui se corrige
        self._enc_scale = (XRP_COUNTS_PER_REV / counts_per_rev if counts_per_rev else 1.0) * (-1 if reverse_encoder else 1)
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

    def set_encoder(self, counts_per_rev=None, reverse=False):
        """Configura el encoder despues de crear el motor (lo usa el bloque 'motor encoder').

        counts_per_rev: cuentas por vuelta (el motor del XRP da 585). reverse=True: el encoder
        cuenta hacia abajo cuando el motor recibe potencia positiva. El angulo vuelve a 0."""
        self._enc_scale = (XRP_COUNTS_PER_REV / counts_per_rev if counts_per_rev else 1.0) * (-1 if reverse else 1)
        self.reset_angle(0)

    # ---- medidas ----
    def _raw(self):
        return self._dir * self._enc_scale * _hw().motor_angle(self.port) / self._ratio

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
    def _measure(self, now, dt=None):
        """Mide el angulo y la velocidad. dt (s) lo da el bucle de control con resolucion de
        microsegundos; sin dt se calcula con los milisegundos de 'now'."""
        a = self.angle()
        if self._last_t is not None:
            if dt is None:
                dt = _diff(now, self._last_t) / 1000.0
            if dt > 0:
                v = (a - self._last_angle) / dt
                self._speed = 0.6 * self._speed + 0.4 * v
        self._last_angle, self._last_t = a, now
        return a

    def _update(self, now, dt, measure=True):
        a = self._measure(now, dt) if measure else self._last_angle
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

    def _pid(self, a, dt, integrate=False, tolerance=0.0):
        c = self.control
        err = self._x_ref - a
        if integrate and abs(err) <= tolerance:
            # sujetando y ya cerca: no empujar. Con motores de mucha friccion (TT), corregir un error
            # tan pequeno solo hace zumbar el motor hasta que da un tiron, a veces al lado contrario
            self._integral = 0.0
            return 0.0
        if not integrate and not INTEGRATE_MOVING:
            self._integral *= 0.9          # se descarga mientras se mueve
        elif c.ki:
            # la parte integral solo puede aportar hasta INTEGRAL_MAX de esfuerzo: sirve para vencer la
            # friccion, no para acelerar a fondo cuando el robot esta sujeto y luego se suelta o se levanta
            lim = INTEGRAL_MAX / c.ki
            self._integral = _clamp(self._integral + err * dt, -lim, lim)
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
        self._decel = [750.0, 750.0]                    # frenada: mm/s2 (recta), grados/s2 (giro)
        self._rev = None            # (arrancar, frenar) al ir hacia atras; None = igual que hacia adelante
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
        self._settling = False      # ajuste final: la trayectoria termino y se empujan las ruedas a su sitio
        self._off_f = 0.0           # correccion del giroscopio que se aplica (encoders - gyro, filtrada)
        self._last_eh = None
        self._h_int = 0.0           # integral del error de rumbo (correccion con giroscopio)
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
            self._off_f = self._raw_offset()

    @staticmethod
    def _accel_pair(v):
        if isinstance(v, (tuple, list)):
            if len(v) != 2:
                raise ValueError("settings: la aceleracion es un numero o dos (arrancar, frenar)")
            return abs(v[0]), abs(v[1])
        return abs(v), abs(v)

    def _straight_accel(self, direction):
        """(arrancar, frenar) en mm/s2 para ir hacia adelante (direction >= 0) o hacia atras."""
        if direction < 0 and self._rev is not None:
            return self._rev
        return self._settings[1], self._decel[0]

    def settings(self, straight_speed=None, straight_acceleration=None, turn_rate=None, turn_acceleration=None,
                 reverse_acceleration=None):
        """Como en Pybricks, cada aceleracion puede ser un numero (arrancar y frenar igual) o dos:
        straight_acceleration=(1750, 800) arranca a 1750 mm/s2 y frena a 800.
        reverse_acceleration: valores propios para ir hacia atras; la base los usa sola. Si despues se
        pone straight_acceleration sin reverse_acceleration, vuelve a valer para los dos sentidos."""
        if reverse_acceleration is not None:
            reverse_acceleration = self._accel_pair(reverse_acceleration)
        vals = [straight_speed, straight_acceleration, turn_rate, turn_acceleration]
        s, dec = self._settings, self._decel
        if reverse_acceleration is None and all(v is None for v in vals):
            return (s[0], s[1] if s[1] == dec[0] else (s[1], dec[0]),
                    s[2], s[3] if s[3] == dec[1] else (s[3], dec[1]))
        for i, v in enumerate(vals):
            if v is None:
                continue
            if i == 1 or i == 3:
                s[i], dec[i // 2] = self._accel_pair(v)
                if i == 1:
                    self._rev = None
            else:
                s[i] = abs(v)
        if reverse_acceleration is not None:
            self._rev = reverse_acceleration

    def use_gyro(self, use_gyro):
        # el angulo sigue siendo continuo al cambiar de modo
        current = self.angle()
        self._gyro = bool(use_gyro)
        if self._gyro:
            self._gyro_off = self._gyro_h() - current    # aqui se crea y calibra el giroscopio (~1 s, robot quieto)
        self._h_off = self._enc_h() - current
        self._off_f = self._raw_offset()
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
        cands_d = []
        if abs(D) > 1e-6:
            cands_v.append(vd / abs(D))
            a, d = self._straight_accel(D)
            cands_a.append(a / abs(D))
            cands_d.append(d / abs(D))
        if abs(H) > 1e-6:
            cands_v.append(s[2] / abs(H))
            cands_a.append(s[3] / abs(H))
            cands_d.append(self._decel[1] / abs(H))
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
        self._traj = _Trajectory(0.0, 1.0, max(v0, 0.0), vmax, acc, v_end, min(cands_d))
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

    async def follow_line(self, left, right, distance, speed=None, gain=0.8, then=Stop.HOLD, deadband=8):
        """Sigue una linea con dos sensores (uno a cada lado de ella) hasta recorrer `distance` mm.

        gain: grados/s de giro por cada punto de diferencia entre los dos sensores. Si el robot se mueve en
        zigzag, baja la ganancia o la velocidad; si se sale en las curvas, sube la ganancia. Con sensores
        distintos, calibralos (LightSensor(..., black=, white=)) para que lean igual sobre el mismo suelo.
        deadband: un sensor que ve menos de esos puntos de negro (0 a 100) se toma como blanco puro. Asi manda
        el sensor que de verdad ve la linea, y una diferencia minima entre los dos sensores no tuerce al robot."""
        v = abs(self._settings[0] if speed is None else speed)
        d0 = self.distance()
        try:
            dec = self._straight_accel(distance)[1] or 1.0
            frenar = 0.0 if then == Stop.NONE else 1.0       # con Stop.NONE no se frena: el siguiente tramo sigue
            while abs(self.distance() - d0) + frenar * (abs(self._speed_d) * FOLLOW_LAG + self._speed_d * self._speed_d / (2.0 * dec)) < abs(distance):   # frena a tiempo
                dl = 100.0 - left.reflection()          # 0 = blanco ... 100 = negro
                dr = 100.0 - right.reflection()
                if dl < deadband:
                    dl = 0.0
                if dr < deadband:
                    dr = 0.0
                self.drive(v if distance >= 0 else -v, gain * (dr - dl))   # la linea a la derecha: girar a la derecha
                await _sleep_ms(LOOP_MS)
            if then == Stop.NONE:
                return
            self.drive(0, 0)
            t0 = _now()
            while (abs(self._speed_d) > 20 or abs(self._speed_h) > 15) and _diff(_now(), t0) < 1500:
                await _sleep_ms(LOOP_MS)
            self._set_mode_stop(then if then in (Stop.BRAKE, Stop.COAST, Stop.COAST_SMART) else Stop.HOLD)
        except asyncio.CancelledError:
            self.stop()
            raise

    async def move_by(self, dx, dy, then=Stop.HOLD):
        heading = -math.degrees(math.atan2(dy, dx))      # eje Y a la izquierda; giro a la derecha positivo
        await self.turn(heading, then=Stop.HOLD, absolute=True)
        await self.straight(math.sqrt(dx * dx + dy * dy), then=then)

    # ---- bucle de control ----
    def _update(self, now, dt, dt_real=None):
        # dt: paso del control (limitado a LOOP_MS tras una pausa). dt_real: tiempo que paso de verdad.
        # Las velocidades se miden con el tiempo real: tras una pausa de ~150 ms (limpieza de memoria)
        # dividir el giro de esa pausa por 10 ms daba una velocidad 15 veces mayor, y la correccion del
        # atraso del gyro movia las ruedas varios grados de golpe: el giro frenaba en seco y seguia (medido).
        if dt_real is None:
            dt_real = dt
        d = self._enc_d()
        h = self.angle()
        if hasattr(self, "_last_d"):
            if dt_real > 0:
                self._speed_d = 0.6 * self._speed_d + 0.4 * (d - self._last_d) / dt_real
                self._speed_h = 0.6 * self._speed_h + 0.4 * (h - self._last_h) / dt_real
        self._last_d, self._last_h = d, h
        if self._gyro and dt_real > 0:
            # El giroscopio llega unos ms tarde (filtro del sensor + lectura cada ~5 ms): girando a 170
            # grados/s, el rumbo del giroscopio va ~1 grado por detras. Usado sin mas para corregir las
            # ruedas, el robot se pasaba ~1,5 grados al final del giro y luego volvia (medido). Se
            # descuenta ese atraso: velocidad de giro de los encoders x GYRO_LAG.
            eh = self._enc_h()
            rate = (eh - self._last_eh) / dt_real if self._last_eh is not None else 0.0
            self._last_eh = eh
            target = self._raw_offset() - rate * GYRO_LAG
            self._off_f += (target - self._off_f) * min(1.0, dt_real / 0.05)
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
            self._settling = False
            if t >= self._traj.T:
                settle = SETTLE_EFFORT > 0
                if self._then == Stop.NONE:
                    self._traj = None
                    self._vd_target, self._vh_target = self._vd_ref, self._vh_ref
                    self._done = True
                elif (self._wheels_settled() if settle else self._on_target()) or \
                        (t >= self._traj.T + (SETTLE_TIME if settle else 0.5) and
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
                    # la trayectoria termino pero las ruedas no estan en su sitio: ajuste final
                    self._settling = settle
                    # Esperarlo hacia una pausa de 0,12-0,2 s entre rectas (medido). Si ya casi llego, el
                    # programa sigue. Un movimiento nuevo parte del final calculado, no del medido, asi que
                    # el error no se acumula; si no hay otro, el ajuste final continua.
                    # Los giros si lo esperan: tardan 0,01-0,05 s (medido) y 5 grados de rueda son 2 de rumbo.
                    if settle and self._then == Stop.HOLD and abs(self._H) < 1e-6 and self._wheels_near() and not _collect_pending():
                        self._done = True
        else:
            self._settling = False
            # frenar = ir hacia una velocidad menor (o hacia 0)
            a, d = self._straight_accel(self._vd_ref or self._vd_target)
            step_d = (d if abs(self._vd_target) < abs(self._vd_ref) else a) * dt
            step_h = (self._decel[1] if abs(self._vh_target) < abs(self._vh_ref) else s[3]) * dt
            self._vd_ref += _clamp(self._vd_target - self._vd_ref, -step_d, step_d)
            self._vh_ref += _clamp(self._vh_target - self._vh_ref, -step_h, step_h)
            self._d_ref += self._vd_ref * dt
            self._h_ref += self._vh_ref * dt
        self._drive_wheels(dt)

    def _raw_offset(self):
        """Diferencia entre el rumbo de los encoders y el del giroscopio (patinaje de las ruedas)."""
        if not self._gyro:
            return 0.0
        return (self._enc_h() - self._h_off) - (self._gyro_h() - self._gyro_off)

    def _heading_error_offset(self):
        """Con gyro: la correccion que se aplica a las ruedas (_raw_offset sin el atraso del gyro, ver _update)."""
        if not self._gyro:
            return 0.0
        return self._off_f

    def _on_target(self):
        tol_mm = 5.0 / self._deg_per_mm * 2      # unos milimetros
        tol_deg = 2.0
        d_err = abs(self._d_ref - self._enc_d())
        h_err = abs(self._h_ref - self._h_meas())
        slow = abs(self._speed_d) < 30 and abs(self._speed_h) < 20
        return d_err <= max(tol_mm, 2.0) and h_err <= tol_deg and slow

    def _wheels_settled(self):
        """Las dos ruedas paradas y a menos de SETTLE_TOL grados de su sitio."""
        for m in (self.left, self.right):
            if abs(m._x_ref - m.angle()) > SETTLE_TOL or abs(m._speed) >= 40:
                return False
        return True

    def _wheels_near(self):
        """Las dos ruedas casi en su sitio y casi paradas: se puede empezar el movimiento siguiente."""
        for m in (self.left, self.right):
            if abs(m._x_ref - m.angle()) > CHAIN_TOL or abs(m._speed) > CHAIN_SPEED:
                return False
        return True

    def _settle_effort(self, m, err, u, dt):
        """Ajuste final de una rueda. Cerca del final el control da muy poco esfuerzo (1 grado de giro del
        robot = ~3 %) y los motores TT necesitan 5-8 % para moverse, asi que el robot se quedaba 1-2
        grados pasado (medido). Aqui una rueda parada fuera de su sitio recibe al menos SETTLE_EFFORT,
        que sube con SETTLE_RAMP mientras no se mueva."""
        if abs(m._speed) >= 40:          # todavia se mueve: el control normal la frena
            m._kick = 0.0
            return u
        if abs(err) <= SETTLE_TOL:
            m._kick = 0.0
            return 0.0
        k = getattr(m, "_kick", 0.0)
        k = SETTLE_EFFORT if k <= 0 else min(k + SETTLE_RAMP * dt, 0.3)
        m._kick = k
        e = max(abs(u), k) if u * err > 0 else k
        return e if err > 0 else -e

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
        # Correccion de rumbo con el giroscopio mientras se mueve. Corregir solo con la posicion de cada
        # rueda es muy debil: 0,5 grados de rumbo son ~1,4 grados de rueda, ~2 % de esfuerzo, y el robot
        # iba torcido ~0,5 grados en cada recta (medido: ~1 mm de lado por recta, 20 mm en 20 rectas).
        # Solo en rectas (el movimiento no cambia el rumbo). En los giros el robot va un poco atrasado al
        # acelerar y adelantado al frenar; la integral juntaba ese atraso, empujaba de mas a mitad de giro
        # y luego frenaba de golpe: el robot se paraba antes del final y volvia a girar (medido en el XRP).
        hc = 0.0
        if self._gyro and self._traj is not None and not self._settling and HEADING_KP and abs(self._H) < 1e-6:
            err = self._h_ref - self._h_off - self.angle()
            self._h_int = _clamp(self._h_int + err * dt, -HEADING_I_MAX / max(HEADING_KI, 1e-6),
                                 HEADING_I_MAX / max(HEADING_KI, 1e-6))
            hc = HEADING_KP * err + HEADING_KI * self._h_int
        else:
            self._h_int = 0.0
        for m, x, v, sg in ((self.left, xl, vl, 1.0), (self.right, xr, vr, -1.0)):
            m._x_ref = x
            m._v_ref = v
            a = m.angle()
            holding = self._traj is None and self._vd_target == 0 and self._vh_target == 0 \
                and abs(self._vd_ref) < 1 and abs(self._vh_ref) < 1
            m._effort = m._pid(a, dt, holding, HOLD_TOLERANCE if holding else 0.0)
            if self._settling and self._traj is not None:
                m._effort = self._settle_effort(m, x - a, m._effort, dt)
            elif hc:
                m._effort = _clamp(m._effort + sg * hc, -m.control.duty_limit, m.control.duty_limit)
            m._check_stall(_now())
            _hw().motor_effort(m.port, m._dir * m._effort)


# ---------------------------------------------------------------------------
# Sensores y hub
# ---------------------------------------------------------------------------


_SERVOS = []


class Servo:
    """Servo del XRP (puertos S1-S4). No mide su posicion: angle() es el ultimo angulo enviado.

        arm = Servo(Port.S1)
        await arm.run_target(180, 90)                  # ir a 90 grados a 180 grados/s y quedarse ahi
        await arm.run_angle(90, -30, then=Stop.COAST)  # bajar 30 grados y soltarlo
        arm.run(60)                                    # subir despacio hasta que se pida parar
        arm.hold()                                     # parar y quedarse quieto haciendo fuerza
        arm.stop()                                     # soltar (sin fuerza)

    Como en Motor, los movimientos aceptan then= y wait=:
      Stop.HOLD / Stop.BRAKE / Stop.NONE: al llegar sigue haciendo fuerza en ese angulo (un servo no
          tiene freno pasivo; BRAKE y NONE hacen lo mismo que HOLD).
      Stop.COAST: al llegar lo suelta.
    Los angulos van de 0 a 200 grados (lo que permite XRPLib: pulso de 0,5 a 2,5 ms). Muchos servos
    giran solo 180: prueba los extremos con cuidado."""

    MIN = 0.0
    MAX = 200.0
    CENTER = 90.0

    def __init__(self, port=Port.S1):
        # Port.A-D son numeros (motores); los servos usan Port.S1-S4
        if port not in (Port.S1, Port.S2, Port.S3, Port.S4):
            raise ValueError("Servo: usa Port.S1, Port.S2, Port.S3 o Port.S4")
        self.port = int(port[1:])
        self._angle = None          # ultimo angulo enviado (None: no se sabe donde esta)
        self._task = None
        self._speed = 0.0
        self._free = True           # True: sin pulso (suelto)
        self._gen = 0               # cambia con cada orden nueva: corta el movimiento que esperaba
        _SERVOS.append(self)

    # --- estado ---------------------------------------------------------------
    def angle(self):
        """Ultimo angulo enviado (None si aun no se ha movido ni se uso reset_angle)."""
        return self._angle

    def speed(self):
        """Velocidad con que se esta moviendo ahora (grados/s, 0 si esta quieto)."""
        return self._speed

    def done(self):
        return self._task is None

    def reset_angle(self, angle=None):
        """Le dice a la libreria donde esta el servo, sin moverlo, para que el primer movimiento sea
        suave en vez de un salto. Sin argumento usa la posicion actual conocida."""
        if angle is not None:
            self._angle = _clamp(angle, self.MIN, self.MAX)

    # --- interno --------------------------------------------------------------
    def _send(self, a):
        a = _clamp(a, self.MIN, self.MAX)
        self._angle = a
        self._free = False
        _hw().servo_angle(self.port, a)

    def _release(self):
        self._free = True
        _hw().servo_angle(self.port, None)

    def _cancel(self):
        t = self._task
        self._task = None
        self._speed = 0.0
        self._gen += 1
        if t is not None and t is not _current_task():
            try:
                t.cancel()
            except Exception:
                pass

    def _apply_then(self, then):
        if then in (Stop.COAST, Stop.COAST_SMART):
            self._release()

    async def _start_pos(self):
        """Si no se sabe donde esta, lo lleva al centro de golpe y espera (no se puede medir)."""
        if self._angle is None:
            self._send(self.CENTER)
            await _sleep_ms(SERVO_FIRST_MS)

    async def _ramp(self, speed, target):
        """Lleva el servo hasta target a 'speed' grados/s (0: de golpe, esperando lo que tarda)."""
        target = _clamp(target, self.MIN, self.MAX)
        g = self._gen
        if not speed or self._angle is None:
            # sin velocidad, o primera vez (no se sabe donde esta el servo): ir directo y esperar lo
            # que tarda un servo comun en llegar (no lo puede medir)
            prev = self._angle
            self._speed = SERVO_SPEED if prev is None or target >= prev else -SERVO_SPEED
            self._send(target)
            ms = SERVO_FIRST_MS if prev is None else abs(target - prev) * 1000.0 / SERVO_SPEED
            await _sleep_ms(int(ms))
            return
        speed = abs(speed)
        start = self._angle
        if self._free:
            self._send(start)       # estaba suelto: volver a sujetarlo donde se quedo
        T = abs(target - start) / speed
        self._speed = speed if target >= start else -speed
        t0 = _now()
        while True:
            if self._gen != g:
                return                   # otra orden (hold, stop, otro movimiento) lo corto
            t = _diff(_now(), t0) / 1000.0
            if t >= T:
                break
            self._send(start + (target - start) * t / T)
            await _sleep_ms(20)          # el servo recibe un pulso cada 20 ms
        if self._gen == g:
            self._send(target)

    async def _run_task(self, coro, then):
        g = self._gen
        try:
            await coro
            if self._gen == g:
                self._apply_then(then)
        finally:
            if self._task is _current_task() or self._task is None:
                self._task = None
                self._speed = 0.0

    async def _go(self, coro, then, wait):
        self._cancel()
        if wait:
            g = self._gen
            try:
                await coro
                if self._gen == g:
                    self._apply_then(then)
            finally:
                if self._gen == g:
                    self._speed = 0.0
        else:
            self._task = asyncio.create_task(self._run_task(coro, then))

    # --- movimientos (como Motor) ----------------------------------------------
    async def run_target(self, speed, target_angle, then=Stop.HOLD, wait=True):
        """Va al angulo a 'speed' grados/s (0: de golpe). Con wait=False el programa sigue."""
        await self._go(self._ramp(speed, target_angle), then, wait)

    async def run_angle(self, speed, rotation_angle, then=Stop.HOLD, wait=True):
        """Gira 'rotation_angle' grados desde el ultimo angulo enviado (el signo da el sentido)."""
        base = self.CENTER if self._angle is None else self._angle
        await self.run_target(speed, base + rotation_angle, then, wait)

    async def run_time(self, speed, time, then=Stop.HOLD, wait=True):
        """Se mueve a 'speed' grados/s (con signo) durante 'time' ms. Si llega al limite se queda ahi
        hasta que pase el tiempo."""
        async def _timed():
            g = self._gen
            await self._start_pos()
            t0 = _now()
            await self._ramp(speed, self._angle + speed * time / 1000.0)
            left = time - _diff(_now(), t0)
            if left > 0 and self._gen == g:
                self._speed = 0.0
                await _sleep_ms(int(left))
        await self._go(_timed(), then, wait)

    def run(self, speed):
        """Empieza a moverse a 'speed' grados/s (con signo) y el programa sigue. Para al llegar al
        limite (0 o 200) o con hold(), brake(), stop() u otro movimiento."""
        async def _forever():
            await self._start_pos()
            await self._ramp(speed, self.MAX if speed > 0 else self.MIN)
        self._cancel()
        if speed:
            self._task = asyncio.create_task(self._run_task(_forever(), Stop.HOLD))
            self._speed = float(speed)

    def track_target(self, target_angle):
        """Salta al angulo al instante, sin esperar (para seguir un valor que cambia en un bucle)."""
        self._cancel()
        self._send(target_angle)

    def hold(self):
        """Para y se queda haciendo fuerza en el angulo actual."""
        self._cancel()
        if self._angle is not None:
            self._send(self._angle)

    def brake(self):
        """Igual que hold(): un servo no tiene freno pasivo."""
        self.hold()

    def stop(self):
        """Suelta el servo: deja de hacer fuerza."""
        self._cancel()
        self._release()


def _current_task():
    try:
        return asyncio.current_task()
    except Exception:
        return None


class UltrasonicSensor:
    def __init__(self, port=None):
        self.port = port

    def distance(self):
        return _hw().distance_mm()


class LightSensor:
    """Sensor de linea (reflectancia) del XRP: el izquierdo y el derecho de la placa (no hay central).

        izquierdo = LightSensor(Side.LEFT, black=14, white=87)
        izquierdo.reflection()      # 0 = negro ... 100 = blanco

    black y white son lo que lee ESE sensor sobre tu negro y sobre tu blanco (examples/calibrar_sensor_linea.py
    los mide). La lectura se reparte entre los dos: asi 0 es tu linea y 100 tu suelo aunque cada sensor, o cada
    lona, lea distinto. Sin ellos (0 y 100) devuelve la lectura sin corregir."""

    def __init__(self, side=Side.LEFT, black=0, white=100):
        if side not in (Side.LEFT, Side.RIGHT):
            raise ValueError("LightSensor: el XRP tiene sensor izquierdo y derecho (Side.LEFT, Side.RIGHT)")
        self.side = side
        self.calibrate(black, white)

    def calibrate(self, black=0, white=100):
        """Lo que lee el sensor sobre negro y sobre blanco (sin corregir). Hacen falta al menos 5 puntos de diferencia."""
        if abs(white - black) < 5:
            raise ValueError("LightSensor: black y white casi iguales (%s y %s): mide otra vez" % (black, white))
        self._black = float(black)
        self._white = float(white)

    def raw(self):
        """Lectura sin corregir, de 0 (negro) a 100 (blanco)."""
        return _hw().reflection(self.side)

    def reflection(self):
        x = (self.raw() - self._black) / (self._white - self._black) * 100.0
        return 0.0 if x < 0 else 100.0 if x > 100 else x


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

    def set_scale(self, factor):
        """Corrige la escala del giroscopio (cambia GYRO_SCALE). Va al principio, antes de moverse:
        a mitad de programa el rumbo saltaria."""
        global GYRO_SCALE
        if not 0.8 <= factor <= 1.2:
            raise ValueError("gyro scale: pon un factor cercano a 1 (por ejemplo 0.9955)")
        GYRO_SCALE = factor


_BTN_HOLD = [0]     # > 0: el programa esta usando el boton (wait_for_press), no debe detenerlo


def _refresh_voltage():
    """Mide la bateria al empezar un programa. Devuelve (voltios, factor) o None."""
    f = getattr(_hw(), "refresh_voltage", None)
    return f() if f else None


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


GC_IN_WAIT_MS = 150     # en un wait() de al menos esto, con nada en movimiento, se libera la memoria ahi (0 = no)
GC_BETWEEN_MOVES = True  # liberar la memoria tambien entre un movimiento y otro, con el robot parado


def _all_still():
    for db in _DRIVEBASES:
        if db._traj is not None or db._settling:
            return False
        if db._vd_target or db._vh_target or abs(db._speed_d) > 30 or abs(db._speed_h) > 20:
            return False                # drive() en marcha, o todavia frenando
    for m in _MOTORS:
        if m._traj is not None or m._mode == "duty" or abs(m._speed) >= 40:
            return False
        if m._mode == "track" and (abs(m._v_ref) > 1 or m._speed_target):
            return False                # run() en marcha
    for sv in _SERVOS:
        if sv._task is not None or sv._speed:
            return False
    return True


_GC = [0, 0]        # ms de la ultima limpieza de memoria; cada cuantos ms conviene otra (0 = sin calcular)


def _collect():
    _gc.collect()
    _GC[0] = _now()


def _collect_start():
    """Limpia la memoria al empezar y calcula cada cuanto repetirlo: el control gasta ~450 KB por segundo
    (medido), asi que con 8 MB se llena en ~19 s. Se limpia a la mitad, cada 9 s como maximo."""
    _collect()
    free = getattr(_gc, "mem_free", None)     # no existe en el ordenador
    _GC[1] = min(9000, free() // 900) if free else 9000


def _collect_pending():
    """Toca limpiar la memoria: el movimiento que termina espera a quedar quieto, para hacerlo ahi. Con poca
    memoria (placas sin PSRAM) la limpieza es corta y muy seguida: no vale la pena esperar por ella."""
    return GC_BETWEEN_MOVES and _GC[1] >= 2000 and _diff(_now(), _GC[0]) >= _GC[1]


async def _finish_moves():
    """Al acabar el programa, deja terminar el ajuste final del ultimo movimiento (SETTLE_TIME como mucho)."""
    t0 = _now()
    while any(db._done and db._traj is not None for db in _DRIVEBASES) and _diff(_now(), t0) < 1000:
        await _sleep_ms(LOOP_MS)


def _collect_if_still():
    """La llama el control al final de cada vuelta. Sin esto, un programa de movimientos seguidos (sin
    wait) llenaba la memoria y la limpieza automatica lo congelaba ~185 ms a mitad de un movimiento: las
    ruedas quedaban 40 grados corridas y el control las corregia de golpe (medido). Entre dos
    movimientos el robot esta parado y esa pausa no hace nada."""
    if not GC_BETWEEN_MOVES or not _GC[1] or _diff(_now(), _GC[0]) < _GC[1] or not _all_still():
        return False
    _collect()
    return True


async def wait(time):
    # Liberar memoria congela el programa ~100-170 ms en el XRP (8 MB de memoria). Si pasa a mitad de
    # una recta los motores siguen con la misma fuerza ese rato: un salto (medido). Hacerlo aqui, en una
    # espera con el robot quieto, evita casi siempre que pase en movimiento. La espera dura lo mismo.
    if GC_IN_WAIT_MS and time >= GC_IN_WAIT_MS and _all_still():
        t = _now()
        _collect()
        time -= _diff(_now(), t)
    await _sleep_ms(max(0, time))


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
    for sv in _SERVOS:
        try:
            sv.stop()
        except Exception:
            pass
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


_CTL_LOG = []

# Vueltas del control que llegaron tarde (mas de LATE_S): (ms, cuanto tardo en ms, que se movia).
# Para diagnostico: ver examples/diagnostico_giros.py.
LATE_LOG = []


def _late_phase():
    for db in _DRIVEBASES:
        if db._traj is not None:
            t = _diff(_now(), db._t0) / 1000.0
            return "base %.0f%%" % (100.0 * t / db._traj.T if db._traj.T else 100)
        if db._active:
            return "base quieta"
    for m in _MOTORS:
        if m._traj is not None:
            return "motor"
    return "-"


async def _control_loop():
    us = getattr(_hw(), "now_us", None)       # el tiempo entre vueltas se mide en microsegundos
    last = _now()
    last_us = us() if us else 0
    calc_ms = 0
    cleaned = False
    while True:
        # ritmo fijo: descuenta lo que tardo el calculo. En un XRP real el calculo tarda 8-10 ms, y
        # esperar LOOP_MS completos hacia vueltas de ~19 ms: el giro iba a pasos (medido)
        await _sleep_ms(max(1, LOOP_MS - calc_ms))
        now = _now()
        if us:
            t_us = us()
            dt = _diff(t_us, last_us) / 1000000.0
            last_us = t_us
        else:
            dt = _diff(now, last) / 1000.0
        last = now
        if dt <= 0:
            continue
        dt_m = dt
        if dt > LATE_S:
            # una vuelta muy atrasada (el programa se congelo un momento). Los motores siguieron con
            # la misma potencia, asi que el robot siguio avanzando: las trayectorias siguen con el
            # tiempo real (antes se pausaban, y el robot, que ya estaba mas adelante, retrocedia hasta
            # la referencia: el "giro al lado contrario"). Solo se limita el dt del control.
            if len(LATE_LOG) < 60 and not cleaned:
                LATE_LOG.append((now, int(dt * 1000), _late_phase()))
            dt = LOOP_MS / 1000.0
        try:
            # lo primero: leer los encoders de todos los motores. El tiempo entre lecturas es
            # entonces el de la vuelta, sin que le sume lo que tardo el resto del calculo (varia
            # 1-3 ms y ensuciaba la velocidad estimada, que usa la parte derivativa del control)
            for m in _MOTORS:
                m._measure(now, dt_m)
            for db in _DRIVEBASES:
                db._update(now, dt, dt_m)
            for m in _MOTORS:
                if m._mode != "external":
                    m._update(now, dt, False)
            if LOG_CONTROL and len(_CTL_LOG) < LOG_MAX:
                row = [now, int(dt * 1000000)]
                for m in _MOTORS[:2]:
                    row.append(round(m._last_angle or 0.0, 1))
                    row.append(round(m._effort, 3))
                _CTL_LOG.append(tuple(row))
            if us:
                calc_ms = _diff(us(), t_us) // 1000
            cleaned = _collect_if_still()
            if cleaned:
                calc_ms = LOOP_MS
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
    _refresh_voltage()
    _collect_start()

    async def _main():
        ctl = asyncio.create_task(_control_loop())
        main_task = asyncio.create_task(coro)
        btn = asyncio.create_task(_stop_button_watch(main_task))
        try:
            result = await main_task
            await _finish_moves()
            return result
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


def run_with_button(main, led=True, verbose=True, repeat=False):
    """Programa controlado con el boton del XRP (es lo que usan los bloques por defecto).

        run_with_button(main)       # main es la funcion async, SIN parentesis

    - Pulsa el boton para EMPEZAR el programa.
    - Pulsalo otra vez para DETENERLO (los motores quedan sueltos).
    - Pulsalo de nuevo para ejecutar el programa OTRA VEZ, desde el principio.
    - Cuando el programa termina solo (o con un error), run_with_button termina y el editor vuelve a
      mostrar RUN. Con repeat=True vuelve a esperar el boton, como antes.
    Mientras espera, el LED de la placa queda encendido. Cada vez que empieza, la distancia y el
    angulo de las bases de traccion y el rumbo del giroscopio vuelven a 0; los angulos de los motores
    y las variables globales no se reinician.
    Un error en el programa se imprime. 'stop program' (SystemExit) termina todo.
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
                bat = _refresh_voltage()
                if bat and bat[1] < 0.99:
                    say("Bateria %.1f V: esfuerzo limitado al %d %% para que los motores reciban ~%.0f V." % (bat[0], round(bat[1] * 100), MOTOR_VOLTAGE))
                say("Programa iniciado (vez %d). Pulsa el boton para detenerlo." % runs)
                stopped = []
                btn = None
                try:
                    _reset_for_new_run()
                    _collect_start()
                    main_task = asyncio.create_task(main())
                    btn = asyncio.create_task(_stop_button_watch(main_task, stopped))
                    await main_task
                    await _finish_moves()
                    say("El programa termino.")
                    if not repeat:
                        return
                except asyncio.CancelledError:
                    if not stopped:
                        raise                 # cancelado desde fuera: terminar
                    say("Programa detenido con el boton.")
                except SystemExit:
                    raise
                except Exception as e:
                    _print_error(e)
                    if not repeat:
                        return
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
