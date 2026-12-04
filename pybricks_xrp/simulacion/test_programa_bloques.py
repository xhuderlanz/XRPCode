"""
Prueba de punta a punta: corre el Python que generaron los bloques
(programa_de_bloques.py) sobre el XRP simulado de test_pybricks_xrp.py.

    python3 test_programa_bloques.py

El programa: un cuadrado de 300 mm, y en cada lado el brazo (motor C) sube 180 grados
y baja a 0 mientras el robot avanza y gira.
"""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, ".."))
import pybricks_xrp as pb  # noqa: E402

# reutiliza el hardware simulado de las otras pruebas (sin correrlas)
src = open(os.path.join(here, "test_pybricks_xrp.py")).read()
head = src.split("# ---------------------------------------------------------------- motores")[0]
ns = {"__file__": os.path.join(here, "test_pybricks_xrp.py")}
exec(head, ns)
hw = ns["fresh"](slip=1.0)

arm_log = []
orig = hw.motor_effort


def spy(port, e):
    if port == 3:
        arm_log.append(hw.m[3].angle)
    orig(port, e)


hw.motor_effort = spy

code = open(os.path.join(here, "programa_de_bloques.py")).read()
g = {"__name__": "__main__"}
exec(compile(code, "programa_de_bloques.py", "exec"), g)

ok = True


def check(name, cond, extra=""):
    global ok
    ok &= bool(cond)
    print(("PASS" if cond else "FAIL"), name, extra)


db = g["drive_base"]
check("el robot dio la vuelta al cuadrado (360 grados)", abs(hw.heading_true - 360) < 3, "%.1f" % hw.heading_true)
check("y avanzo 4 x 300 mm (mas el tramo final de drive)", 1195 < db.distance() < 1300, "%.0f mm" % db.distance())
check("el brazo subio a ~180 grados", max(arm_log) > 175, "max %.1f" % max(arm_log))
check("el brazo termino abajo (~0)", abs(hw.m[3].angle) < 4, "%.1f" % hw.m[3].angle)
print("ALL OK" if ok else "SOME FAILED")
