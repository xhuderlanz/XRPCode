"""
Corre examples/calibrar_robot.py entero con robots simulados de medidas conocidas y un usuario simulado
que contesta las preguntas, alinea las ruedas y el robot, y mide con la regla. Comprueba que el programa
encuentra las medidas reales.

    python3 test_calibrar.py
"""
import builtins
import contextlib
import io
import json
import math
import os
import random
import re
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, ".."))
import pybricks_xrp as pb  # noqa: E402

head = open(os.path.join(here, "test_pybricks_xrp.py")).read().split(
    "# ---------------------------------------------------------------- motores")[0]
ns = {"__file__": os.path.join(here, "test_pybricks_xrp.py")}
exec(head, ns)
SimHW = ns["SimHW"]
CODIGO = open(os.path.join(here, "..", "examples", "calibrar_robot.py")).read()
ok = True


def check(name, cond, extra=""):
    global ok
    ok &= bool(cond)
    print(("PASS" if cond else "FAIL"), name, extra)


class Robot(SimHW):
    """rueda, eje: medidas reales (mm). cuentas: por vuelta. k: lo que marca el giroscopio por grado real."""

    def __init__(self, rueda, eje, cuentas, rev=1, dirs=(1, 1), k=1.0, signo=-1, vmax=2400.0):
        super().__init__(slip=1.0)
        self.rueda, self.eje, self.k, self.signo, self.dirs = rueda, eje, k, signo, dirs
        self.slip = 155.0 / eje
        for p in (1, 2):
            self.m[p].vmax = vmax
            self.enc_factor[p] = cuentas / 585.0
            self.enc_sign[p] = rev
        self.en_aire = True

    def _wheel_mm(self, port):
        if self.en_aire:
            return 0.0
        return self.m[port].angle * self.dirs[port - 1] / 360.0 * math.pi * self.rueda

    def suelo(self, si):
        self._advance()
        self.en_aire = not si

    def imu_yaw(self):
        self._advance()
        return self.signo * self.heading_true * self.k


class Usuario:
    def __init__(self, hw, medidas, resbala=None, regla=0.5):
        self.hw, self.med, self.resbala, self.regla = hw, medidas, resbala, regla
        self.giro0 = [0, 0]
        self.preguntas = []
        self.acel = 0
        self.origen = None
        self.rnd = random.Random(3)

    def marca(self, p):
        return self.hw.m[p].angle

    def pos(self):
        h = self.hw
        h._advance()
        x0, y0, a0 = self.origen
        dx, dy, a = h.x - x0, h.y - y0, math.radians(a0)
        return (dx * math.cos(a) - dy * math.sin(a), -(dx * math.sin(a) + dy * math.cos(a)))   # adelante, derecha

    def __call__(self, texto=""):
        h, r = self.hw, None
        h._advance()
        self.preguntas.append(texto)
        p = 1 if "IZQUIERDA" in texto else 2
        med = lambda v: "%.1f" % (v + self.rnd.uniform(-self.regla, self.regla))
        for clave, v in self.med.items():
            if clave in texto:
                return str(v)
        if "dejar la marca ARRIBA" in texto:
            self.p = p
            self.marca0 = h.m[p].angle
            r = ""
        elif "Ahora lleva la marca con la mano hasta las 12" in texto:
            m = h.m[self.p]                             # la deja en vueltas exactas, con 2 grados de error de ojo
            self.vueltas = round((m.angle - self.marca0) / 360.0)
            m.angle = self.marca0 + 360.0 * self.vueltas + self.rnd.uniform(-2, 2)
            m.omega = 0
            r = ""
        elif "Vueltas completas" in texto:
            if not getattr(self, "repetido", False) and "pude contar" in texto:
                self.repetido = True               # la primera vez "no pudo contar": debe repetir sin romperse
                r = "0"
            else:
                r = str(abs(self.vueltas))
        elif "ADELANTE (s/n)" in texto:
            p = self.rueda_actual = 1 if len([q for q in self.preguntas if "ADELANTE (s/n)" in q]) == 1 else 2
            r = "s" if h.dirs[p - 1] == 1 else "n"
        elif "ATRAS (s/n)" in texto:
            r = "s"
        elif "Primero gira un poco" in texto:
            h.suelo(True)
            r = ""
        elif "Alinea el robot" in texto or "Marca con cinta" in texto:
            if "Aceleracion" in texto:
                self.acel = int(texto.split("Aceleracion ")[1].split(":")[0])
                self.tramos = (1, 2) if "1 tramo y" in texto else (2, 1)
            self.origen = (h.x, h.y, h.heading_true)
            r = ""
        elif "parte de atras del robot (mm)" in texto:
            r = med(self.pos()[0])
        elif "adelante, - atras" in texto:
            x = self.pos()[0]
            if self.resbala and "Aceleracion" in "".join(self.preguntas[-2:]):
                f, b = self.resbala(self.acel)
                x += 10 * (self.tramos[0] * f - self.tramos[1] * b)
            r = med(x)
        elif "derecha, - izquierda" in texto:
            r = med(self.pos()[1])
        elif "camino mas corto" in texto:               # alinea el robot con la cinta
            a0 = self.origen[2]
            h.heading_true = a0 + 360.0 * round((h.heading_true - a0) / 360.0) + self.rnd.uniform(-0.3, 0.3)
            r = ""
        elif texto.endswith("Pulsa Enter: ") or texto.startswith("Desde donde"):
            r = ""
        if r is None:
            raise AssertionError("pregunta sin respuesta: " + texto)
        return r


def calibra(hw, usuario, archivo):
    pb._MOTORS.clear()
    pb._DRIVEBASES.clear()
    pb._IMUS.clear()
    pb.set_hardware(hw)
    g = {"__name__": "__main__"}
    out = io.StringIO()
    antes, builtins.input = builtins.input, usuario
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(CODIGO.replace('"/calibracion.json"', repr(archivo)), "calibrar_robot.py", "exec"), g)
    except Exception:
        print(out.getvalue()[-2500:])
        raise
    finally:
        builtins.input = antes
        pb.HEADING_SIGN, pb.GYRO_SCALE = -1, 1.0
    return g["D"], out.getvalue()


def medidas(cuentas, rueda, grosor, eje, espacio=1200):
    return {"Cuentas por vuelta de fabrica": cuentas, "Diametro de la rueda": rueda, "Grosor": grosor,
            "Distancia entre ruedas": eje, "Espacio libre en mm": espacio}


CASOS = (
    # nombre, robot real, lo que dice el usuario
    ("Yahboom (ficha 2340, real 2535, encoder al reves)", dict(rueda=61.4, eje=159, cuentas=2535, rev=-1, k=1 / 0.9955),
     medidas(2340, 62, 20, 170)),
    ("XRP de serie", dict(rueda=60, eje=155, cuentas=585, vmax=1400.0), medidas(585, 60, 18, 155, 700)),
    ("solo pulsos (585 en vez de 2535), motor derecho invertido, giroscopio al reves",
     dict(rueda=88, eje=120, cuentas=2535, dirs=(1, -1), k=1.02, signo=1), medidas(585, 87, 25, 125)),
)
tmp = tempfile.mkdtemp()
for i, (nombre, real, dice) in enumerate(CASOS):
    hw = Robot(**real)
    for p in (1, 2):
        hw.m[p].flip = False
    u = Usuario(hw, dice)
    D, out = calibra(hw, u, os.path.join(tmp, "c%d.json" % i))
    c = real["cuentas"]
    check(nombre + ": cuentas", abs(D["cuentas_izq"] / c - 1) < 0.003 and abs(D["cuentas_der"] / c - 1) < 0.003,
          "%s / %s (real %s)" % (D["cuentas_izq"], D["cuentas_der"], c))
    check(nombre + ": rueda", abs(D["rueda_real"] / real["rueda"] - 1) < 0.005, "%s (real %s)" % (D["rueda_real"], real["rueda"]))
    check(nombre + ": separacion", abs(D["eje_real"] - real["eje"]) < 1.5, "%s (real %s)" % (D["eje_real"], real["eje"]))
    check(nombre + ": giroscopio", abs(D["gyro"] * real.get("k", 1) - 1) < 0.0015, "%s (real %.4f)" % (D["gyro"], 1 / real.get("k", 1)))
    check(nombre + ": aceleracion 800 si no resbala", D["acel"] == 800, str(D["acel"]))
    check(nombre + ": los cuadrados cierran", all(math.hypot(*D["cuadrado_" + s]) < 15 for s in ("derecha", "izquierda")),
          str([D["cuadrado_derecha"], D["cuadrado_izquierda"]]))
    check(nombre + ": termina las 4 etapas y da el programa", D["etapa"] == 4 and "COPIA ESTO" in out)
    check(nombre + ": no imprime el signo mayor (el editor creeria que el programa termino)",
          chr(62) not in out + "".join(u.preguntas))
    trozo = out.split("set up) ===\n")[1].split("# y al principio")[0]
    g = {}
    pb._MOTORS.clear()
    exec(compile(trozo, "resultado", "exec"), g)
    check(nombre + ": el programa que imprime se puede ejecutar", g["drive_base"].axle_track == D["eje_real"])
    pb.HEADING_SIGN, pb.GYRO_SCALE = -1, 1.0

# resbala con aceleraciones altas: debe bajar hasta la que no resbala
hw = Robot(rueda=60, eje=155, cuentas=585, vmax=1400.0)
u = Usuario(hw, medidas(585, 60, 18, 155), resbala=lambda a: (2.0, 1.0) if a > 500 else (0.1, 0.1))
arch = os.path.join(tmp, "r.json")
D, out = calibra(hw, u, arch)
check("resbala: baja la aceleracion a 450", D["acel"] == 450, str(D["acel"]))
pasa = [float(x) for x in re.findall(r"-?\d+\.\d+", [l for l in out.splitlines() if "Por cada tramo" in l][0])]
check("resbala: separa lo que se pasa al avanzar (2,0) y al retroceder (1,0)",
      abs(pasa[0] - 2) < 0.3 and abs(pasa[1] - 1) < 0.3, str(pasa))

# seguir otro dia: con la etapa 2 guardada empieza en la 3 y no vuelve a pedir los datos
d = json.load(open(arch))
d["etapa"] = 2
json.dump(d, open(arch, "w"))
u = Usuario(hw, {})
D, out = calibra(hw, u, arch)
check("seguir: continua en la etapa 3 sin pedir los datos", "ETAPA 3" in out and "ETAPA 2" not in out and D["etapa"] == 4)

# encoder desconectado: lo dice y no sigue
hw = Robot(rueda=60, eje=155, cuentas=585)
hw.enc_factor[1] = 0.0
D, out = calibra(hw, Usuario(hw, medidas(585, 60, 18, 155)), os.path.join(tmp, "e.json"))
check("encoder sin cuentas: avisa y se detiene", "El encoder no cuenta" in out and D["etapa"] == 0)

print("ALL OK" if ok else "SOME FAILED")
