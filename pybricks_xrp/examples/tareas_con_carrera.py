from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)
pinza = Motor(Port.D, Direction.CLOCKWISE)


# Cierra la pinza hasta que choca con algo (tope o pieza)
async def cerrar_pinza():
    angulo = await pinza.run_until_stalled(200, then=Stop.HOLD, duty_limit=40)
    print("la pinza se detuvo en", angulo, "grados")


async def main():
    # La base avanza 600 mm mientras se cierra la pinza.
    # Con race=False se esperan las dos tareas.
    await multitask(drive_base.straight(600), cerrar_pinza())
    # Soltar: abrir la pinza 90 grados (hacia el otro lado)
    await pinza.run_angle(300, -90)


run_task(main())
