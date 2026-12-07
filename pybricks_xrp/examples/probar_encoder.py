# Mide el encoder de un motor conectado al XRP (por ejemplo un motor TT de otra marca).
# Usa XRPLib directamente, no pybricks_xrp. NO PROBADO en un robot real.
#
# Antes de correrlo: baterias puestas e interruptor encendido, y la rueda LIBRE (levanta el robot).
from XRPLib.encoded_motor import EncodedMotor
import time

PUERTO = 3          # 1 = A (izquierdo), 2 = B (derecho), 3 = C, 4 = D

m = EncodedMotor.get_default_encoded_motor(PUERTO)

# 1) Cuentas por vuelta: gira la rueda UNA vuelta completa a mano, despacio.
m.reset_encoder_position()
print("Gira la rueda UNA vuelta completa a mano. Tienes 6 segundos...")
time.sleep(6)
cuentas = m.get_position_counts()
print("cuentas en una vuelta:", cuentas, "(el motor del XRP da unas 585)")

# 2) Sentido: con esfuerzo positivo, las cuentas deben SUBIR.
#    MIRA LA RUEDA mientras gira: para el robot, "adelante" es hacia donde rodaria al avanzar.
print("Ahora el motor gira 1.5 s. Mira si la rueda gira hacia ADELANTE.")
m.reset_encoder_position()
m.set_effort(0.5)
time.sleep(1.5)
m.set_effort(0)
despues = m.get_position_counts()
print("con esfuerzo +0.5 durante 1.5 s:", despues, "cuentas")
print("velocidad aproximada:", round(abs(despues) / 1.5), "cuentas/s")
if despues > 0:
    print("OK: el encoder cuenta hacia arriba al avanzar")
elif despues < 0:
    print("REVERSA: usa Motor(..., reverse_encoder=True)")
else:
    print("SIN CUENTAS: el encoder no se esta leyendo (cableado, alimentacion o conector)")
