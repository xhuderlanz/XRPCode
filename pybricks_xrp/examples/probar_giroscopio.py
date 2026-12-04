from pybricks_xrp import *

# Prueba del sentido del giroscopio: durante 10 segundos imprime el rumbo.
# Mientras corre, gira el robot A MANO hacia la derecha: el numero debe SUBIR.
hub = XRPHub()


async def main():
    hub.imu.reset_heading(0)
    for i in range(50):
        print("rumbo:", hub.imu.heading())
        await wait(200)


run_task(main())
