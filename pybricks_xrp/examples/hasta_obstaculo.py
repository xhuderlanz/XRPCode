from pybricks_xrp import *

# set up
hub = XRPHub()
left_motor = Motor(Port.A, Direction.CLOCKWISE)
right_motor = Motor(Port.B, Direction.CLOCKWISE)
drive_base = DriveBase(left_motor, right_motor, 60, 155)
distancia = UltrasonicSensor()


# Esta tarea termina cuando hay algo a menos de 150 mm
async def esperar_obstaculo():
    while distancia.distance() > 150:
        await wait(10)


async def avanzar():
    while True:
        drive_base.drive(150, 0)
        await wait(100)


async def main():
    # race=True: cuando la primera tarea termina, se cancela la otra
    await multitask(esperar_obstaculo(), avanzar(), race=True)
    drive_base.stop()
    await hub.speaker.beep(800, 200)
    print("me detuve a", distancia.distance(), "mm")


run_task(main())
