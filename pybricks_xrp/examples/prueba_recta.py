from pybricks_xrp import *

# Prueba de recta: avanza 1000 mm. Mide con una regla cuanto avanzo de verdad
# y cuanto se desvio hacia un lado: ver docs, "Calibrar el robot".
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)

USAR_GYRO = True          # pon False para probar solo con los encoders (ruedas)
drive_base.use_gyro(USAR_GYRO)
reloj = StopWatch()


async def main():
    await drive_base.straight(1000)
    print("la base dice:", drive_base.distance(), "mm en", reloj.time(), "ms")


run_task(main())
