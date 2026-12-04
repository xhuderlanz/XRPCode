from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)


async def main():
    await drive_base.straight(250)
    await drive_base.turn(90)


run_task(main())
