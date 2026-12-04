from pybricks_xrp import *

# Prueba de giro: 16 giros de 90 grados EN EL MISMO SITIO = 4 vueltas completas (1440 grados).
# Marca con cinta la direccion inicial del robot. Al terminar deberia mirar a la misma direccion.
# Mide con un transportador cuantos grados se paso (+) o le faltaron (-): ver docs, "Calibrar el robot".
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)

USAR_GYRO = True          # pon False para probar solo con los encoders (ruedas)
drive_base.use_gyro(USAR_GYRO)


async def main():
    for i in range(16):
        await drive_base.turn(90)
    print("giro segun la base:", drive_base.angle(), "grados (esperado: 1440)")
    if USAR_GYRO:
        print("rumbo del giroscopio:", hub.imu.heading())


run_task(main())
