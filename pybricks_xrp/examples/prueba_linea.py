# Prueba de seguir una linea con los dos sensores del XRP, ANTES de hacerlo con bloques.
#
# Los motores estan puestos para el XRP-bc2ec (Yahboom, 2535 cuentas, encoder invertido). Con otros motores,
# cambia esas lineas por las que te dio calibrar_robot.py.
# 1. Corre calibrar_sensor_linea.py y copia aqui los cuatro numeros.
# 2. Pon el robot con la linea NEGRA ENTRE los dos sensores (uno a cada lado, sin tocarla), apuntando a lo largo.
# 3. Pulsa RUN: muestra lo que lee cada sensor (con la linea entre los dos deben leer cerca de 100) y sale
#    enseguida. Despues avanza DISTANCIA mm siguiendo la linea y muestra las lecturas cada 100 mm.
#
# Sube la VELOCIDAD de a poco (120, 200, 330). El boton del XRP detiene el robot.
from pybricks_xrp import *

# --- cambia estos numeros -----------------------------------------------------------------------
# De calibrar_sensor_linea.py: el lado (Side) de cada sensor y lo que lee sobre tu negro y tu blanco.
# "Izquierdo" y "derecho" son los TUYOS, mirando el robot desde atras. En el XRP-bc2ec XRPLib los llama al reves.
LADO_IZQ, NEGRO_IZQ, BLANCO_IZQ = Side.RIGHT, 13, 25
LADO_DER, NEGRO_DER, BLANCO_DER = Side.LEFT, 11, 28
DISTANCIA = 400                    # mm
VELOCIDAD = 330                    # mm/s
GANANCIA = 0.5                     # grados/s por punto de diferencia entre los sensores. Zigzag: baja a 0.3; se sale en curvas: sube a 0.8
DEADBAND = 8                       # un sensor con menos de estos puntos de negro cuenta como blanco puro
# ------------------------------------------------------------------------------------------------

hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
left_motor.set_encoder(2535, True)        # TUS motores: 2535 cuentas por vuelta, encoder invertido
right_motor.set_encoder(2535, True)       # (si no, el robot sale disparado hacia atras)
left_motor.control.limits(speed=2400)
right_motor.control.limits(speed=2400)
drive_base = DriveBase(left_motor, right_motor, 61.4, 159)
drive_base.settings(straight_speed=2000, straight_acceleration=800, turn_rate=200, turn_acceleration=(1000, 400))
izquierdo = LightSensor(LADO_IZQ, black=NEGRO_IZQ, white=BLANCO_IZQ)
derecho = LightSensor(LADO_DER, black=NEGRO_DER, white=BLANCO_DER)


def lecturas():
    return "izq %5.1f  der %5.1f  (sin corregir: %5.1f %5.1f)" % (
        izquierdo.reflection(), derecho.reflection(), izquierdo.raw(), derecho.raw())


async def main():
    print("Lecturas al empezar: " + lecturas())
    inicio = drive_base.distance()
    while True:
        falta = DISTANCIA - (drive_base.distance() - inicio)     # lo que falta de verdad (los milimetros no se acumulan)
        if falta < 2:
            break
        ultimo = falta <= 100
        await drive_base.follow_line(izquierdo, derecho, min(100, falta), speed=VELOCIDAD, gain=GANANCIA,
                                     then=Stop.HOLD if ultimo else Stop.NONE, deadband=DEADBAND)
        print("faltaban %3.0f mm (real %4.0f)  %s" % (falta, drive_base.distance() - inicio, lecturas()))
    print("Listo. Recorrio %.0f mm." % drive_base.distance())


run_task(main())
