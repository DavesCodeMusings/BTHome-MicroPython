# This example shows an occupancy sensor that updates once per
# second while the microcontroller is awake (not in deep sleep.)
# Some parts are ESP32 specific, but most code is portable.

import asyncio

import aioble
from bthome import BTHome
from machine import Pin, deepsleep

BLE_ADV_INTERVAL_uS = 250000
AWAKE_TIME_SECS = 60  # How long to spend advertising.
SLEEP_TIME_SECS = 120  # How long to spend in deep sleep.
STATUS_LED_GPIO = 2  # LED to show we're awake and advertising.

status = Pin(STATUS_LED_GPIO, Pin.OUT)
beacon = BTHome("mmWave", debug=True)


async def read_sensor(occupied_pin):
    status.on()
    beacon.text = "ElectricEye"  # This never changes, so it's outside the loop.
    for t in range(AWAKE_TIME_SECS):
        beacon.occupancy = bool(occupied_pin.value())  # This may change, so it's inside the loop.
        print("Occupy sensor shows:", beacon.occupancy)
        await asyncio.sleep(1)
    print("Going to sleep.")
    status.off()
    deepsleep(SLEEP_TIME_SECS * 1000)  # Do nothing for a while to reduce power consuption.


async def communicate_readings():
    while True:  # Loop forever, because deep sleep will eventually end it.
        print("Constructing advertising payload")
        bthome_advert = beacon.pack_advertisement(
            BTHome.OCCUPANCY_BINARY, BTHome.TEXT_BYTES
        )
        try:
            await aioble.advertise(
                BLE_ADV_INTERVAL_uS,
                adv_data=bthome_advert,
                connectable=False,
                timeout_ms = 1000,  # Only advertise for a second to prevent stale data.
            )
        except asyncio.TimeoutError:
            continue  # Don't care, because we're not connection oriented.


async def main():
    gpio13 = Pin(13, Pin.IN)  # This is where the LDC2410C occupancy sense output is wired.
    task1 = asyncio.create_task(read_sensor(gpio13))
    task2 = asyncio.create_task(communicate_readings())
    await asyncio.gather(task1, task2)


asyncio.run(main())
