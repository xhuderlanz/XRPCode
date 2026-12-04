from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)

# Velocidad y aceleracion de la base (los valores por defecto de Pybricks)
drive_base.settings(200, 750, 150, 750)


async def main():
    for lado in range(4):
        await drive_base.straight(300)
        await drive_base.turn(90)
    print("distancia:", drive_base.distance(), "mm  giro:", drive_base.angle(), "grados")


run_task(main())
