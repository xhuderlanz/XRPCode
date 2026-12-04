from pybricks_xrp import *

# Prueba de repeticion: el robot va y vuelve 10 veces.
# Al final deberia estar donde empezo. Mide con una regla cuanto se corrio.
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)


async def main():
    for i in range(10):
        await drive_base.straight(500)
        await drive_base.turn(180)
        await drive_base.straight(500)
        await drive_base.turn(180)
    print("distancia segun el robot:", drive_base.distance(), "mm")
    print("giro segun el robot:", drive_base.angle(), "grados (deberia ser 3600)")


run_task(main())
