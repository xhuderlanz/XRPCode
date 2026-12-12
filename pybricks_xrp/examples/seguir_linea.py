from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)
sensor_izquierdo = LightSensor(Side.LEFT)       # pon black= y white= con calibrar_sensor_linea.py
sensor_derecho = LightSensor(Side.RIGHT)
reloj = StopWatch()


async def main():
    # Seguidor de linea proporcional: el giro es proporcional a la diferencia
    # entre los dos sensores. Corre durante 3 segundos.
    while reloj.time() < 3000:
        error = sensor_izquierdo.reflection() - sensor_derecho.reflection()
        drive_base.drive(100, 0.8 * error)
        await wait(10)
    drive_base.stop()


run_task(main())
