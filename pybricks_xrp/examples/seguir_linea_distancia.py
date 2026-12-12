from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)
# black y white: salen de calibrar_sensor_linea.py
sensor_izquierdo = LightSensor(Side.LEFT, black=14, white=87)
sensor_derecho = LightSensor(Side.RIGHT, black=12, white=90)


async def main():
    # Sigue la linea 500 mm con los sensores a cada lado de ella y se detiene ahi
    await drive_base.follow_line(sensor_izquierdo, sensor_derecho, 500, speed=100, gain=0.8)


run_task(main())
