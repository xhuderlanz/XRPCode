from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)
arm = Motor(Port.C, Direction.CLOCKWISE)


async def arm_up_down():
  await arm.run_angle(500, 180, then=Stop.HOLD)
  await arm.run_target(500, 0, then=Stop.HOLD)


async def main():
  for count in range(4):
    await wait(0)
    async def _task_1():
      await drive_base.straight(300, then=Stop.HOLD)
      await drive_base.turn(90, then=Stop.HOLD)
    async def _task_2():
      await arm_up_down()
    await multitask(_task_1(), _task_2(), race=False)
  async def _task_3():
    drive_base.drive(100, 0)
  async def _task_4():
    await wait(1000)
  await multitask(_task_3(), _task_4(), race=True)
  drive_base.stop()
  print(drive_base.angle())


run_task(main())
