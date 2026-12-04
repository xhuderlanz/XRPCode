from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)
arm = Motor(Port.C, Direction.CLOCKWISE)


# Una tarea propia: sube el brazo y lo baja
async def mover_brazo():
    await arm.run_angle(500, 180)
    await arm.run_angle(500, -180)


async def main():
    # El robot avanza Y el brazo se mueve, a la vez.
    # multitask espera a que terminen las dos.
    await multitask(drive_base.straight(400), mover_brazo())
    # Despues, gira y mueve el brazo otra vez, tambien a la vez.
    await multitask(drive_base.turn(90), mover_brazo())


run_task(main())
