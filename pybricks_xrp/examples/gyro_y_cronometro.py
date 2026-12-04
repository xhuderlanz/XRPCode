from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)
reloj = StopWatch()

# Usar el giroscopio para girar y avanzar recto (corrige el patinaje)
drive_base.use_gyro(True)


async def main():
    await drive_base.turn(90)
    await drive_base.straight(200)
    # Girar hasta apuntar a 0 grados (la direccion con la que empezo el programa)
    await drive_base.turn(0, absolute=True)
    print("tarde", reloj.time(), "ms; rumbo", hub.imu.heading())


run_task(main())
