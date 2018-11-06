import time

import adafruit_max31865
import board
import busio
import digitalio

from brewtalroaster.settings import BrewtalSettings


class RunRoast:
    def __init__(self, roastid):
        self.roast_id = roastid
        self.settings = BrewtalSettings.get()
        self.settings.current_roast_id = roastid
        self.settings.last_update_time = time.time()
        self.settings.save()
        pass

    def start_roast(self):
        self._run_roast()

        return self.roast_id

    async def _run_roast(self):
        while not self.roast_complete():
            time.sleep(0.1)

    def roast_complete(self):
        return False

    @staticmethod
    def get_bean_temp():
        spi = busio.SPI(board.SCLK, MOSI=board.MOSI, MISO=board.MISO)
        cs = digitalio.DigitalInOut(board.D5)
        sensor = adafruit_max31865.MAX31865(spi, cs)
        return round(sensor.temperature, 1)
