from pybricks_xrp import *

# LEVANTA EL ROBOT: las ruedas giran en el aire a toda potencia.
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
arm = Motor(Port.C, Direction.CLOCKWISE)


async def main():
    for nombre, motor in (("izquierdo", left_motor), ("derecho", right_motor), ("brazo", arm)):
        v = await motor.calibrate()
        print("motor", nombre, ": velocidad maxima medida =", round(v), "grados/s")
        print("   max_speed queda en", round(motor.control.max_speed))
        await wait(500)


run_task(main())
