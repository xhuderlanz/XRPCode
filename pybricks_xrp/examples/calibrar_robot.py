# Calibra desde cero cualquier robot con esta placa (dos ruedas con encoder en los puertos A y B).
#
# Pulsa RUN y contesta las preguntas en el Shell (escribe y pulsa Enter). No hay que cambiar nada aqui.
#   Etapa 1: encoder     (robot LEVANTADO)  cuentas reales por vuelta, sentido y velocidad maxima
#   Etapa 2: rectas      (en el suelo)      diametro real de la rueda y aceleracion sin resbalar
#   Etapa 3: giros       (en el suelo)      escala del giroscopio y separacion real entre ruedas
#   Etapa 4: cuadrados   (en el suelo)      comprobacion, primero a la derecha y luego a la izquierda
#
# Necesitas: una regla, cinta para marcar el suelo y un marcador para las ruedas. LIMPIA LAS RUEDAS ANTES.
# Cada etapa se guarda en el robot: puedes parar (boton del XRP mientras se mueve) y seguir otro dia.
import json
import pybricks_xrp as pb
from pybricks_xrp import *

ARCHIVO = "/calibracion.json"
VUELTAS = 10                      # vueltas de rueda de la etapa 1
CICLOS = 10                       # repeticiones de la etapa 2
GIROS = 20                        # giros de 90 de la etapa 3 (20 = 5 vueltas). Multiplo de 4
CUADRADOS = 5                     # cuadrados a cada lado en la etapa 4
ACELS = (800, 600, 450, 300)      # mm/s2 que se prueban, de mas a menos
TOL_RECTAS = 10                   # mm aceptables despues de CICLOS repeticiones
GIRO = (200, (1000, 400))         # grados/s y grados/s2 (arrancar, frenar)

hub = XRPHub()
izq = Motor(Port.A)
der = Motor(Port.B)
base = DriveBase(izq, der, 60, 155)
D = {}                            # datos y resultados


class Parado(Exception):
    pass


# --------------------------------------------------------------- preguntas
def pide(texto, defecto=None, minimo=None, maximo=None):
    """Pide un numero. Enter = el valor entre corchetes."""
    while True:
        t = input(texto + (" [%s]: " % defecto if defecto is not None else ": ")).strip().replace(",", ".")
        if not t and defecto is not None:
            return float(defecto)
        try:
            v = float(t)
        except ValueError:
            print("   Escribe solo un numero, por ejemplo 12.5")
            continue
        if (minimo is not None and v < minimo) or (maximo is not None and v > maximo):
            print("   Debe estar entre", minimo, "y", maximo)
            continue
        return v


def si(texto):
    while True:
        t = input(texto + " (s/n): ").strip().lower()[:1]
        if t in ("s", "n"):
            return t == "s"


def enter(texto):
    input(texto + " Pulsa Enter: ")


def corre(tarea, *datos):
    """Corre un movimiento. Al terminar, los motores quedan sueltos. El boton del XRP lo detiene."""
    r = []

    async def prog():
        print("   Quita las manos. Empieza tras 3 pitidos:")
        for i in (3, 2, 1):
            print("   ", i)
            await pita(600, 150)
            await wait(850)
        await pita(1200, 150)
        r.append(await tarea(*datos))

    run_task(prog())
    if not r:
        raise Parado()
    return r[0]


async def pita(frecuencia, ms):
    try:
        await hub.speaker.beep(frecuencia, ms)
    except Exception:
        pass                          # sin zumbador, el programa sigue igual


def guarda(etapa):
    D["etapa"] = etapa
    with open(ARCHIVO, "w") as f:
        json.dump(D, f)


def aplica():
    """Pone en el robot los valores que se conocen hasta ahora."""
    pb.HEADING_SIGN = D.get("signo", -1)
    pb.GYRO_SCALE = D.get("gyro", 1.0)
    for m, n in ((izq, "izq"), (der, "der")):
        m._dir = D.get("dir_" + n, 1)
        m.set_encoder(D.get("cuentas_" + n, D["cuentas"]), D.get("rev_" + n, False))
        m.control.limits(speed=D.get("vmax", 1000))
    base.wheel_diameter = D.get("rueda_real", D["rueda"])
    base._deg_per_mm = 360.0 / (3.14159265 * base.wheel_diameter)
    base.axle_track = D.get("eje_real", D["eje"])
    a = D.get("acel", ACELS[0])
    base.settings(straight_speed=velocidad(), straight_acceleration=a, turn_rate=GIRO[0], turn_acceleration=GIRO[1])


def velocidad():
    """Velocidad de las rectas: 60 % de lo que dan los motores, para que el control tenga margen."""
    return round(0.6 * D.get("vmax", 1000) / 360.0 * 3.14159265 * D.get("rueda_real", D["rueda"]), -1)


# --------------------------------------------------------------- datos
def datos():
    print("\n=== DATOS DEL ROBOT ===")
    print("Cuentas por vuelta de la RUEDA segun el fabricante = pulsos del encoder x 4 x reduccion.")
    print("Ejemplos: motor del XRP 585. TT de Yahboom 13 x 4 x 45 = 2340. Si no lo sabes, pon 585.")
    D.clear()
    D["cuentas"] = pide("Cuentas por vuelta de fabrica", 585, 20, 50000)
    print("Con la regla, en milimetros:")
    D["rueda"] = pide("Diametro de la rueda", 60, 20, 200)
    D["grosor"] = pide("Grosor (ancho) de la rueda", 20, 1, 80)
    D["eje"] = pide("Distancia entre ruedas, de centro a centro", 155, 50, 500)
    print("Espacio libre: desde el FRENTE del robot hasta el primer obstaculo. Mira tambien a los lados")
    print("(los cuadrados se alejan unos 30 cm) y pon el mas pequeno. Con 1150 o mas la recta mide 1000 mm.")
    D["espacio"] = pide("Espacio libre en mm", 700, 450, 5000)
    guarda(0)


# --------------------------------------------------------------- etapa 1
async def empuja(m, vueltas):
    """Gira la rueda sin control (no se sabe aun si el encoder es fiable) hasta contar esas vueltas."""
    inicio, pot = m.angle(), 12                      # despacio: asi se pueden contar las vueltas
    visto, reloj = inicio, StopWatch()
    m.dc(pot)
    while abs(m.angle() - inicio) < vueltas * 360:
        await wait(20)
        if reloj.time() > 600:
            if abs(m.angle() - visto) < 10:         # no arranca: un poco mas de potencia
                pot += 3
                if pot > 60:
                    return False
                m.dc(pot)
            visto = m.angle()
            reloj.reset()
    m.stop()
    await wait(300)
    await pita(1200, 700)                           # pitido largo: ya termino
    return True


async def sentido(m):
    m.reset_angle(0)
    m.dc(30)
    await wait(1200)
    a = m.angle()
    m.stop()
    await wait(500)
    return a


async def vel_max():
    return [await izq.calibrate(), await der.calibrate()]


def cuenta_vueltas(m, n, nombre, vueltas):
    """Pone la marca a las 12, gira despacio, y el usuario la vuelve a dejar a las 12: el encoder cuenta todo."""
    while True:
        enter("Rueda %s: gira la rueda con la mano hasta dejar la marca ARRIBA (a las 12)." % nombre)
        m.reset_angle(0)
        print("")
        print("   *** AHORA TIENES QUE CONTAR ***")
        print("   El motor va a girar la rueda despacio, unas %d vueltas. Mira la marca y cuenta en voz alta" % vueltas)
        print("   cada vez que PASE POR ARRIBA (1, 2, 3...). No cuentes la de salida. Cuando suene el pitido")
        print("   largo, el motor se detuvo y ya no cuentes mas.")
        if not corre(empuja, m, vueltas):
            print("   El motor no gira o el encoder no cuenta: revisa el cable y la bateria.")
            raise Parado()
        enter("   Ahora lleva la marca con la mano hasta las 12, por el camino mas corto.")
        reales = pide("   Vueltas completas (las que contaste; si al final la llevaste hacia adelante, suma 1). 0 = no pude contar, repetir",
                      None, 0, 500)
        if reales >= 1:
            return D["cuentas_" + n] * abs(m.angle()) / 360.0 / round(reales)
        print("   Sin problema: lo repetimos.")


def etapa1():
    print("\n=== ETAPA 1: ENCODER ===")
    print("Pon el robot sobre una caja, con las ruedas EN EL AIRE. Haz una marca en el borde de cada rueda.")
    enter("Cuando este listo.")
    for k in ("cuentas_izq", "cuentas_der", "dir_izq", "dir_der", "rev_izq", "rev_der", "vmax"):
        D.pop(k, None)
    aplica()
    for m, n, nombre in ((izq, "izq", "IZQUIERDA"), (der, "der", "DERECHA")):
        print("\nRueda", nombre, "(puerto %s): mira hacia donde gira." % ("A" if n == "izq" else "B"))
        a = corre(sentido, m)
        if abs(a) < 5:
            print("   El encoder no cuenta: revisa el cable y que la bateria este encendida.")
            raise Parado()
        if not si("   Giro esa rueda (y no la otra) hacia ADELANTE"):
            if not si("   Giro esa rueda, pero hacia ATRAS"):
                print("   Los motores estan cambiados: el izquierdo va en el puerto A y el derecho en el B.")
                raise Parado()
            D["dir_" + n] = -1
        D["rev_" + n] = a < 0
        # la rueda derecha empieza con lo medido en la izquierda
        D["cuentas_" + n] = D.get("cuentas_izq", D["cuentas"])
        aplica()
        if n == "izq":
            c = cuenta_vueltas(m, n, nombre, 3)      # primero 3: por si el dato de fabrica esta muy lejos
            print("   Primera medida: %.0f cuentas por vuelta" % c)
            D["cuentas_izq"] = c
            aplica()
        while True:
            c = cuenta_vueltas(m, n, nombre, VUELTAS)
            print("   Medido: %.1f cuentas por vuelta" % c)
            cerca = abs(c / D["cuentas_" + n] - 1) < 0.03
            D["cuentas_" + n] = c
            aplica()
            if cerca:
                break
            print("   Cambio bastante respecto a la medida anterior: la repito para confirmar.")
    a, b = D["cuentas_izq"], D["cuentas_der"]
    if abs(a / b - 1) < 0.01:                        # motores iguales: el mismo numero en los dos
        D["cuentas_izq"] = D["cuentas_der"] = round((a + b) / 2)
    else:
        print("   Las dos ruedas dan cuentas distintas (%.0f y %.0f). Si los motores son iguales, repite." % (a, b))
        D["cuentas_izq"], D["cuentas_der"] = round(a), round(b)
    aplica()
    print("\nVelocidad maxima: las dos ruedas van a girar A TODA POTENCIA. Sigue con el robot levantado.")
    enter("Aleja los dedos y los cables.")
    v = corre(vel_max)
    print("   Medida: %.0f y %.0f grados/s" % (v[0], v[1]))
    if min(v) < 200:
        print("   Muy baja: revisa la bateria y que las ruedas giren libres.")
        raise Parado()
    D["vmax"] = round(0.9 * min(v), -1)
    print("\nRESULTADO: %d / %d cuentas por vuelta (fabrica: %d)" % (D["cuentas_izq"], D["cuentas_der"], D["cuentas"]))
    guarda(1)


# --------------------------------------------------------------- etapa 2
async def prueba_signo():
    base.use_gyro(False)
    h = hub.imu.heading()
    await base.turn(45)
    await wait(300)
    h = hub.imu.heading() - h
    await base.turn(-45)
    await wait(300)
    return h


async def recta(mm):
    hub.imu.reset_heading(0)
    base.use_gyro(True)
    base.settings(straight_acceleration=300)         # muy suave: aqui no debe resbalar
    await base.straight(mm)
    await wait(300)


async def ida_vuelta(tramos, acel):
    hub.imu.reset_heading(0)
    base.use_gyro(True)
    base.settings(straight_acceleration=acel)
    for _ in range(CICLOS):
        for mm in tramos:
            await base.straight(mm)
    await wait(300)


def etapa2():
    print("\n=== ETAPA 2: RECTAS ===")
    print("Robot en el SUELO, ruedas LIMPIAS. Pon una cinta alineada con la parte de atras del robot.")
    for k in ("rueda_real", "acel", "signo"):
        D.pop(k, None)
    aplica()
    enter("Primero gira un poco a la derecha y vuelve, para revisar el giroscopio. No lo toques.")
    h = corre(prueba_signo)
    if abs(h) < 10:
        print("   El giroscopio no noto el giro (%.1f grados). Revisa que las ruedas giren en el suelo." % h)
        raise Parado()
    if h < 0:
        D["signo"] = -pb.HEADING_SIGN
        print("   El giroscopio cuenta al reves: corregido.")
    largo = int(min(1000, D["espacio"] - 150) // 50 * 50)
    for _ in range(4):
        aplica()
        enter("\nAlinea el robot con la cinta. Va a avanzar %d mm, despacio." % largo)
        corre(recta, largo)
        real = pide("   Mide de la cinta a la parte de atras del robot (mm)", None, largo * 0.15, largo * 5)
        D["rueda_real"] = round(base.wheel_diameter * real / largo, 2)
        print("   Diametro corregido: %.2f mm" % D["rueda_real"])
        if abs(real - largo) <= 2:
            break
        print("   Lo compruebo con el valor nuevo.")
    if abs(D["rueda_real"] / D["rueda"] - 1) > 0.04:
        print("   OJO: con la regla mediste %.1f mm. Tanta diferencia suele ser un error en las cuentas" % D["rueda"])
        print("   del encoder: conviene repetir la etapa 1.")

    print("\nAhora ida y vuelta, para ver si resbala. La ida y la vuelta tienen distinto numero de tramos")
    print("para que los errores de los dos sentidos no se tapen entre si.")
    for acel in ACELS:
        D["acel"] = acel
        aplica()
        x = []
        for tramos, texto in (((250, -150, -100), "avanza en 1 tramo y vuelve en 2"),
                              ((150, 100, -250), "avanza en 2 tramos y vuelve en 1")):
            enter("\nAlinea el robot con la cinta. Aceleracion %d: %s, %d veces." % (acel, texto, CICLOS))
            corre(ida_vuelta, tramos, acel)
            x.append(pide("   Mm que quedo del inicio (+ adelante, - atras)", None, -400, 400))
        ida = (2 * x[1] - x[0]) / 3.0 / CICLOS
        vuelta = (x[1] - 2 * x[0]) / 3.0 / CICLOS
        print("   Por cada tramo se pasa %.1f mm al avanzar y %.1f mm al retroceder." % (ida, vuelta))
        if max(abs(x[0]), abs(x[1])) <= TOL_RECTAS:
            print("   Bien: no resbala de forma importante.")
            break
        if acel == ACELS[-1]:
            print("   Sigue resbalando con la aceleracion mas baja: limpia ruedas y suelo, y revisa el peso")
            print("   sobre las ruedas con motor. Despues repite la etapa 2.")
        else:
            print("   Resbala. Limpia las ruedas si no lo has hecho. Pruebo con menos aceleracion.")
    print("\nRESULTADO: rueda %.2f mm, aceleracion %d mm/s2" % (D["rueda_real"], D["acel"]))
    guarda(2)


# --------------------------------------------------------------- etapa 3
async def gira(angulo):
    base.use_gyro(True)
    hub.imu.reset_heading(0)
    base.use_gyro(True)
    i0, d0 = izq.angle(), der.angle()
    for _ in range(GIROS):
        await base.turn(angulo)
    await wait(500)
    return (izq.angle() - i0) - (der.angle() - d0), hub.imu.heading()


def etapa3():
    print("\n=== ETAPA 3: GIROS ===")
    print("Pega una cinta larga y recta en el suelo, junto a un costado del robot. Debe quedar paralela.")
    D.pop("gyro", None)
    D.pop("eje_real", None)
    aplica()
    total = GIROS * 90.0
    m = []
    for lado, texto in ((1, "DERECHA"), (-1, "IZQUIERDA")):
        enter("\nAlinea el robot con la cinta. Dara %d vueltas a la %s, en el sitio." % (GIROS // 4, texto))
        ruedas, final = corre(gira, 90 * lado)
        print("   SIN LEVANTARLO, gira el robot con la mano hasta dejarlo otra vez paralelo a la cinta,")
        enter("   por el camino mas corto.")
        alineado = hub.imu.heading()                 # lo que marca el giroscopio con vueltas exactas
        m.append((ruedas * lado, final * lado, alineado * lado))
        print("   El giroscopio marca %.1f grados; deberian ser %.0f." % (alineado * lado, total))
        if abs(alineado * lado - total) > 60:
            print("   Demasiada diferencia: repite la etapa 3 y deja el robot mirando como al principio.")
            raise Parado()
    # derecha e izquierda juntas: la deriva del giroscopio se cancela
    escala = 2 * total / (m[0][2] + m[1][2])
    ejes = [r * base.wheel_diameter / 2.0 / (total + (f - a) * escala) for r, f, a in m]
    D["gyro"] = round(escala, 4)
    D["eje_real"] = round((ejes[0] + ejes[1]) / 2, 1)
    print("\n   Separacion entre ruedas: %.1f girando a la derecha, %.1f a la izquierda" % (ejes[0], ejes[1]))
    if abs(ejes[0] - ejes[1]) > 4:
        print("   Son distintas: una rueda resbala mas que la otra. Limpialas y repite esta etapa.")
    if abs(D["eje_real"] - D["eje"]) > D["grosor"]:
        print("   OJO: se aleja del valor de la regla (%.0f) mas que el grosor de la rueda. Repite la etapa 2." % D["eje"])
    print("\nRESULTADO: giroscopio %.4f, separacion %.1f mm (regla: %.0f)" % (D["gyro"], D["eje_real"], D["eje"]))
    guarda(3)


# --------------------------------------------------------------- etapa 4
async def cuadrado(lado, angulo):
    hub.imu.reset_heading(0)
    base.use_gyro(True)
    for _ in range(CUADRADOS * 4):
        await base.straight(lado)
        await base.turn(angulo)
    await wait(300)


def etapa4():
    print("\n=== ETAPA 4: CUADRADOS ===")
    aplica()
    lado = int(min(300, D["espacio"] - 200) // 50 * 50)
    metros = CUADRADOS * 4 * lado / 1000.0
    peor = 0
    for signo, texto in ((1, "DERECHA"), (-1, "IZQUIERDA")):
        print("\n%d cuadrados de %d mm girando a la %s. Deja libre ese lado." % (CUADRADOS, lado, texto))
        enter("Marca con cinta la parte de atras y un costado del robot.")
        corre(cuadrado, lado, 90 * signo)
        y = pide("   Mm que quedo del inicio (+ adelante, - atras)", None, -1000, 1000)
        x = pide("   Mm hacia los lados (+ derecha, - izquierda)", None, -1000, 1000)
        e = (x * x + y * y) ** 0.5
        peor = max(peor, e)
        print("   Error: %.0f mm despues de %.1f metros" % (e, metros))
        D["cuadrado_" + texto.lower()] = [y, x]
    print("")
    if peor <= 2.5 * metros:
        print("RESULTADO: muy bien.")
    elif peor <= 6 * metros:
        print("RESULTADO: aceptable. Alinea el robot con una pared o una linea de vez en cuando.")
    else:
        print("RESULTADO: demasiado error. Limpia las ruedas y repite la etapa 3 y despues la 4.")
    guarda(4)


# --------------------------------------------------------------- resumen
def resumen():
    aplica()
    print("\n=== COPIA ESTO EN TU PROGRAMA (o estos numeros en los bloques de set up) ===\n")
    print("from pybricks_xrp import *")
    if D.get("signo", -1) != -1:
        print("import pybricks_xrp\npybricks_xrp.HEADING_SIGN = 1")
    print("\nhub = XRPHub()")
    for nombre, puerto, n in (("left_motor", "A", "izq"), ("right_motor", "B", "der")):
        print("%s = Motor(Port.%s, Direction.%s)" %
              (nombre, puerto, "CLOCKWISE" if D.get("dir_" + n, 1) == 1 else "COUNTERCLOCKWISE"))
        print("%s.set_encoder(%d, %s)" % (nombre, D["cuentas_" + n], D["rev_" + n]))
        print("%s.control.limits(speed=%d)" % (nombre, D["vmax"]))
    print("drive_base = DriveBase(left_motor, right_motor, %s, %s)" % (D["rueda_real"], D["eje_real"]))
    print("drive_base.settings(straight_speed=%d, straight_acceleration=%d," % (velocidad(), D["acel"]))
    print("                    turn_rate=%d, turn_acceleration=(%d, %d))" % (GIRO[0], GIRO[1][0], GIRO[1][1]))
    print("hub.imu.set_scale(%s)" % D["gyro"])
    print("\n# y al principio de main():")
    print("#     hub.imu.reset_heading(0)")
    print("#     drive_base.use_gyro(True)\n")


def principal():
    print("\nCALIBRACION DEL ROBOT. Limpia las ruedas y carga la bateria antes de empezar.")
    hecha = -1
    try:
        with open(ARCHIVO) as f:
            D.update(json.load(f))
        hecha = D["etapa"]
    except (OSError, ValueError, KeyError):
        pass
    desde = 0
    if hecha >= 0:
        print("Hay una calibracion guardada, terminada hasta la etapa %d." % hecha)
        print("0 = empezar de cero con otros datos. 1 a 4 = hacer desde esa etapa. 5 = solo ver el resultado.")
        desde = int(pide("Desde donde", hecha + 1, 0, hecha + 1))
    if desde == 0:
        datos()
        desde = 1
    try:
        for i, etapa in enumerate((etapa1, etapa2, etapa3, etapa4)):
            if i + 1 >= desde:
                etapa()
        resumen()
    except Parado:
        print("\nCalibracion detenida. Lo terminado quedo guardado: pulsa RUN para seguir desde la etapa", D["etapa"] + 1)


principal()
