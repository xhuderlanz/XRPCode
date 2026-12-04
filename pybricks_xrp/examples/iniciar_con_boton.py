from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)


async def main():
    hub.light.on(Color.YELLOW)             # listo: esperando el boton
    await hub.buttons.wait_for_press()     # pulsa el boton del XRP para empezar
    hub.light.on(Color.GREEN)
    await drive_base.straight(300)
    await drive_base.turn(90)
    hub.light.off()


run_task(main())
