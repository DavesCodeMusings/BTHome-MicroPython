# This example advertises a text property, "Hello World!"
# for a period of time, then puts the microcontroller to sleep.
# Some parts are ESP32 specific, but most code is portable.

import asyncio

import aioble
from bthome import BTHome
from machine import Pin, deepsleep

BLE_ADV_INTERVAL_uS = 250000
AWAKE_TIME_SECS = 60  # How long to spend advertising data.
SLEEP_TIME_SECS = 120  # How long to spend in deep sleep.
STATUS_LED_GPIO = 2  # LED to show we're awake and advertising.

status = Pin(STATUS_LED_GPIO, Pin.OUT)
beacon = BTHome("Hello", debug=True)


async def read_sensor():
    status.on()
    beacon.text = "Hello World!"
    await asyncio.sleep(AWAKE_TIME_SECS)
    print("Going to sleep.")
    status.off()
    deepsleep(SLEEP_TIME_SECS * 1000)  # Do nothing for a while to reduce power consuption.


async def communicate_readings():
        print("Constructing advertising payload")
        bthome_advert = beacon.pack_advertisement(
            BTHome.TEXT_BYTES
        )
        await aioble.advertise(
            BLE_ADV_INTERVAL_uS,
            adv_data=bthome_advert,
            connectable=False,
        )


async def main():
    task1 = asyncio.create_task(read_sensor())
    task2 = asyncio.create_task(communicate_readings())
    await asyncio.gather(task1, task2)


asyncio.run(main())
