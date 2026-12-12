"""
Corre cada ejemplo de la documentacion (../examples/*.py) sobre el XRP simulado y comprueba
que termina y que deja el robot donde la documentacion dice.

    python3 test_ejemplos_docs.py
"""
import contextlib
import io
import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, ".."))
import pybricks_xrp as pb  # noqa: E402

src = open(os.path.join(here, "test_pybricks_xrp.py")).read()
head = src.split("# ---------------------------------------------------------------- motores")[0]
ns = {"__file__": os.path.join(here, "test_pybricks_xrp.py")}
exec(head, ns)
fresh = ns["fresh"]

ok = True


def check(name, cond, extra=""):
    global ok
    ok &= bool(cond)
    print(("PASS" if cond else "FAIL"), name, extra)


def close(a, b, tol):
    return abs(a - b) <= tol


def run_example(name, slip=1.0, setup=None):
    hw = fresh(slip=slip)
    if setup:
        setup(hw)
    log = {"arm": [], "tones": hw.tones}
    orig = hw.motor_effort

    def spy(port, e):
        if port in (3, 4):
            log["arm"].append(hw.m[port].angle)
        orig(port, e)

    hw.motor_effort = spy
    code = open(os.path.join(here, "..", "examples", name)).read()
    g = {"__name__": "__main__"}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(code, name, "exec"), g)
    return hw, g, out.getvalue(), log


# primer_programa
hw, g, out, log = run_example("primer_programa.py")
db = g["drive_base"]
check("primer_programa: avanza 250 mm", close(db.distance(), 250, 5), "%.1f" % db.distance())
check("primer_programa: gira 90 grados", close(db.angle(), 90, 3), "%.1f" % db.angle())

# cuadrado
hw, g, out, log = run_example("cuadrado.py")
check("cuadrado: 1200 mm y 360 grados", close(g["drive_base"].distance(), 1200, 6) and close(hw.heading_true, 360, 3),
      "%.0f mm, %.1f" % (g["drive_base"].distance(), hw.heading_true))
check("cuadrado: vuelve al inicio", math.hypot(hw.x, hw.y) < 15, "(%.1f, %.1f)" % (hw.x, hw.y))
check("cuadrado: imprime el resultado", "distancia:" in out, out.strip())

# multitask_brazo
hw, g, out, log = run_example("multitask_brazo.py")
check("multitask_brazo: avanza 400 y gira 90", close(g["drive_base"].distance(), 400, 6) and close(g["drive_base"].angle(), 90, 3))
check("multitask_brazo: el brazo sube ~180 y vuelve a 0", max(log["arm"]) > 175 and close(g["arm"].angle(), 0, 5),
      "max %.1f, final %.1f" % (max(log["arm"]), g["arm"].angle()))

# seguir_linea
hw, g, out, log = run_example("seguir_linea.py")
check("seguir_linea: avanza ~300 mm en 3 s y se detiene", 250 < g["drive_base"].distance() < 330 and hw.m[1].mode == "coast",
      "%.0f mm" % g["drive_base"].distance())

# seguir_linea_distancia: la linea queda entre los dos sensores (misma geometria que en test_pybricks_xrp)
src_l = open(os.path.join(here, "test_pybricks_xrp.py")).read()
head_l = src_l.split("# ---------------------------------------------------------------- motores")[0]
cls_l = src_l[src_l.index("class LineaHW"):src_l.index("def sigue(")]
exec(cls_l, ns)
hw = ns["LineaHW"](1.0)
pb.set_hardware(hw)
hw.y, hw.heading_true = 12.0, 0.0
g = {"__name__": "__main__"}
exec(compile(open(os.path.join(here, "..", "examples", "seguir_linea_distancia.py")).read(), "seguir_linea_distancia.py", "exec"), g)
check("seguir_linea_distancia: recorre 500 mm y queda dentro de la linea", close(g["drive_base"].distance(), 500, 8) and abs(hw.y) < 11,
      "%.0f mm, y %.1f" % (g["drive_base"].distance(), hw.y))
pb._DRIVEBASES.remove(g["drive_base"])

# prueba_linea: misma geometria; imprime lecturas y recorre la distancia
hw = ns["LineaHW"](1.0)
pb.set_hardware(hw)
hw.y, hw.heading_true = 9.0, 0.0
g = {"__name__": "__main__"}
out = io.StringIO()
dormir_p, _t0 = None, None
codigo_p = open(os.path.join(here, "..", "examples", "prueba_linea.py")).read().replace("Side.RIGHT, 13, 25", "Side.LEFT, 20, 70").replace("Side.LEFT, 11, 28", "Side.RIGHT, 10, 90").replace("set_encoder(2535, True)", "set_encoder(585, False)")
with contextlib.redirect_stdout(out):
    exec(compile(codigo_p, "prueba_linea.py", "exec"), g)
check("prueba_linea: recorre 400 mm sin salirse de la linea", close(g["drive_base"].distance(), 400, 10) and abs(hw.y) < 11,
      "%.0f mm, y %.1f" % (g["drive_base"].distance(), hw.y))
check("prueba_linea: imprime las lecturas y termina", "Lecturas al empezar" in out.getvalue() and "400 mm" in out.getvalue() and "Listo" in out.getvalue(), out.getvalue()[-300:])
pb._DRIVEBASES.remove(g["drive_base"])

# hasta_obstaculo
hw, g, out, log = run_example("hasta_obstaculo.py")
check("hasta_obstaculo: se detiene cerca de 150 mm del obstaculo (sueltas, avanza un poco mas)", 100 < hw.distance_mm() < 190, "%.0f mm" % hw.distance_mm())
check("hasta_obstaculo: pitido de 800 Hz", 800 in hw.tones)
check("hasta_obstaculo: ruedas sueltas al terminar", hw.m[1].mode == "coast")
check("hasta_obstaculo: imprime", "me detuve" in out, out.strip())

# gyro_y_cronometro (con patinaje: el gyro corrige)
hw, g, out, log = run_example("gyro_y_cronometro.py", slip=0.9)
check("gyro: termina apuntando al frente (0 grados) pese al patinaje", close(hw.heading_true, 0, 3), "%.1f" % hw.heading_true)
check("gyro: imprime el tiempo", "tarde" in out, out.strip())

# tareas_con_carrera (el motor D tiene un tope en 200 grados)
hw, g, out, log = run_example("tareas_con_carrera.py", setup=lambda h: setattr(h.m[4], "stop_at", 200.0))
check("tareas_con_carrera: avanza 600 mm", close(g["drive_base"].distance(), 600, 8), "%.1f" % g["drive_base"].distance())
check("tareas_con_carrera: la pinza se detuvo en el tope y se abrio 90", close(g["pinza"].angle(), 110, 8), "%.1f" % g["pinza"].angle())
check("tareas_con_carrera: imprime el angulo del tope", "la pinza se detuvo en" in out, out.strip())

# iniciar_con_boton (el boton se pulsa a los 0.5 s y se suelta a los 0.65 s)
hw, g, out, log = run_example("iniciar_con_boton.py", setup=lambda h: setattr(h, "button_script", [(0.5, 0.65)]))
check("iniciar_con_boton: avanza 300 y gira 90 despues de pulsar", close(g["drive_base"].distance(), 300, 6) and close(g["drive_base"].angle(), 90, 3),
      "%.1f mm, %.1f" % (g["drive_base"].distance(), g["drive_base"].angle()))

# prueba_giros (con el patinaje simulado, el gyro corrige: 16 giros = 1440 grados reales)
hw, g, out, log = run_example("prueba_giros.py", slip=0.9)
check("prueba_giros: con gyro 16 giros de 90 = 1440 grados reales aunque patine", close(hw.heading_true, 1440, 8), "%.1f" % hw.heading_true)
check("prueba_giros: imprime el resultado", "giro segun la base" in out, out.strip())

# prueba_recta
hw, g, out, log = run_example("prueba_recta.py")
check("prueba_recta: avanza 1000 mm", close(hw.x, 1000, 10), "%.1f" % hw.x)
check("prueba_recta: imprime la distancia", "la base dice" in out, out.strip())

# diagnostico_control (en la simulacion los motores no son Yahboom)
hw = fresh(slip=1.0)
codigo = open(os.path.join(here, "..", "examples", "diagnostico_control.py")).read().replace("USAR_YAHBOOM = True", "USAR_YAHBOOM = False")
g = {"__name__": "__main__"}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(codigo, "diagnostico_control.py", "exec"), g)
salida = buf.getvalue()
check("diagnostico_control: imprime el resumen y las muestras", "muestras:" in salida and "esfuerzo medio" in salida and "30 muestras" in salida, salida.splitlines()[1] if salida else "")
check("diagnostico_control: imprime el tiempo entre vueltas del control", "tiempo entre vueltas del control (ms)" in salida)

# probar_ganancias (en la simulacion los motores no son Yahboom)
hw = fresh(slip=1.0)
codigo = open(os.path.join(here, "..", "examples", "probar_ganancias.py")).read().replace("USAR_YAHBOOM = True", "USAR_YAHBOOM = False")
g = {"__name__": "__main__"}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(codigo, "probar_ganancias.py", "exec"), g)
salida = buf.getvalue()
lineas = [l for l in salida.splitlines() if "cruces" in l and "corr" in l and "vel " in l]
check("probar_ganancias: imprime una linea por prueba (A a F)", len(lineas) == 6, "%d lineas" % len(lineas))
check("probar_ganancias: el robot no se va lejos (avances alternados)", abs(hw.x) < 600, "x = %.1f mm" % hw.x)
pb.PWM_FREQ = None
pb.INTEGRATE_MOVING = False

# probar_giroscopio
hw, g, out, log = run_example("probar_giroscopio.py")
check("probar_giroscopio: imprime 50 lecturas", out.count("rumbo:") == 50, "%d" % out.count("rumbo:"))

# calibrar_velocidad
hw, g, out, log = run_example("calibrar_velocidad.py", setup=lambda h: setattr(h.m[3], "stop_at", None))
ms = [g[n].control.max_speed for n in ("left_motor", "right_motor", "arm")]
check("calibrar_velocidad: mide ~900 y deja el 90 %", all(700 < m < 900 for m in ms), str([round(m) for m in ms]))
check("calibrar_velocidad: motores parados al terminar", all(hw.m[p].mode == "coast" for p in (1, 2, 3)))

# calibrate con el motor bloqueado: no debe dejar max_speed en 0
hw = fresh(slip=1.0)
stuck = pb.Motor(pb.Port.C)      # el motor 3 simulado tiene un tope en 200 grados


async def calib_bloqueado():
    await stuck.run_angle(500, 300, then=pb.Stop.COAST)   # llega al tope
    return await stuck.calibrate()


v = pb.run_task(calib_bloqueado())
check("calibrate con el motor bloqueado no cambia max_speed", v < 100 and stuck.control.max_speed == 1000.0,
      "medido %.0f, max_speed %.0f" % (v, stuck.control.max_speed))

# repetir_ida_y_vuelta
hw, g, out, log = run_example("repetir_ida_y_vuelta.py")
check("repetir_ida_y_vuelta: vuelve al punto de partida", math.hypot(hw.x, hw.y) < 20, "(%.1f, %.1f)" % (hw.x, hw.y))
check("repetir_ida_y_vuelta: 3600 grados de giro", close(g["drive_base"].angle(), 3600, 12), "%.1f" % g["drive_base"].angle())

# calibrar_sensor_linea: el usuario coloca el robot en tres pasos; el programa debe encontrar negro y blanco
# y averiguar cual sensor es el de su izquierda (aunque XRPLib lo llame RIGHT)
import builtins
import time as _time
L, R = pb.Side.LEFT, pb.Side.RIGHT


def calibra_sensores(pasos):
    """pasos: lo que lee (Side.LEFT, Side.RIGHT) tras cada Enter del usuario: blanco, izquierda negra, derecha negra."""
    hw = fresh(slip=1.0)
    n = [0]

    def falso_input(texto=""):
        n[0] += 1
        return ""

    hw.reflection = lambda side: pasos[min(n[0], len(pasos)) - 1 if n[0] else 0][0 if side == L else 1]
    codigo = open(os.path.join(here, "..", "examples", "calibrar_sensor_linea.py")).read()
    g = {"__name__": "__main__"}
    buf = io.StringIO()
    dormir, entrada = _time.sleep, builtins.input
    _time.sleep, builtins.input = (lambda s: None), falso_input
    try:
        with contextlib.redirect_stdout(buf):
            try:
                exec(compile(codigo, "calibrar_sensor_linea.py", "exec"), g)
            except SystemExit:
                pass
    finally:
        _time.sleep, builtins.input = dormir, entrada
    return buf.getvalue(), g


salida, g = calibra_sensores([(87.0, 90.0), (14.0, 90.0), (87.0, 12.0)])
check("calibrar_sensor_linea: montaje normal, izquierdo es Side.LEFT", "sensor_izquierdo = LightSensor(Side.LEFT, black=14, white=87)" in salida
      and "sensor_derecho = LightSensor(Side.RIGHT, black=12, white=90)" in salida, salida[-900:])
check("calibrar_sensor_linea: montaje normal no avisa de lados cambiados", "OJO" not in salida)
check("calibrar_sensor_linea: el sensor queda calibrado (87 da 100, 14 da 0)",
      close(g["izquierdo"]._white, 87, 0.01) and close(g["izquierdo"]._black, 14, 0.01))
check("calibrar_sensor_linea: no imprime el signo mayor (el editor creeria que termino)", chr(62) not in salida)
salida, g = calibra_sensores([(87.0, 90.0), (87.0, 14.0), (12.0, 90.0)])
check("calibrar_sensor_linea: lados cambiados, izquierdo es Side.RIGHT", "sensor_izquierdo = LightSensor(Side.RIGHT, black=14, white=90)" in salida
      and "sensor_derecho = LightSensor(Side.LEFT, black=12, white=87)" in salida, salida[-900:])
check("calibrar_sensor_linea: lados cambiados avisa con OJO", "OJO" in salida and "Side.RIGHT al sensor de tu izquierda" in salida)
salida, _ = calibra_sensores([(87.0, 90.0), (20.0, 25.0), (87.0, 12.0)])
check("calibrar_sensor_linea: si bajan los dos igual, pide repetir", "no se sabe cual tapaste" in salida and "sensor_izquierdo" not in salida)
salida, _ = calibra_sensores([(87.0, 90.0), (14.0, 90.0), (14.0, 90.0)])
check("calibrar_sensor_linea: si en el paso 3 tapa el mismo, avisa", "No bajo el sensor que esperaba" in salida and "sensor_izquierdo" not in salida)
salida, _ = calibra_sensores([(28.8, 25.2), (28.8, 10.9), (10.0, 25.2)])
check("calibrar_sensor_linea: contraste bajo (14 y 19 puntos) avisa pero calibra", "Poco contraste" in salida
      and "sensor_izquierdo = LightSensor(Side.RIGHT, black=11, white=25)" in salida, salida[-700:])
salida, _ = calibra_sensores([(50.0, 52.0), (48.0, 52.0), (50.0, 50.0)])
check("calibrar_sensor_linea: sin diferencia no calibra", "sensor_izquierdo" not in salida)

# stop_program (el bloque 'stop program' genera raise SystemExit)
hw = fresh(slip=1.0)
left = pb.Motor(pb.Port.A)
right = pb.Motor(pb.Port.B)
db = pb.DriveBase(left, right, 60, 155)


async def parar():
    await db.straight(100)
    raise SystemExit
    await db.straight(100)   # noqa: no debe llegar


try:
    pb.run_task(parar())
except SystemExit:
    pass
check("stop program: termina en el punto y suelta los motores", close(hw.x, 100, 5) and hw.m[1].mode == "coast", "%.1f mm" % hw.x)

print("ALL OK" if ok else "SOME FAILED")
