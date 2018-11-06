import threading
import time

import adafruit_max31865
import board
import busio
import digitalio

from brewtalroaster.settings import BrewtalSettings


def is_roast_complete():
    return False


bean_temp_lock = threading.Lock()


class RunRoast:
    def __init__(self, roastid):
        self.roast_temp_time = list()
        self.roast_start_time = time.time()

        self.roast_id = roastid
        self.settings = BrewtalSettings.get()
        self.settings.current_roast_id = roastid
        self.settings.last_update_time = self.roast_start_time
        self.settings.save()
        pass

    def start_roast(self):
        t = threading.Thread(target=self._run_roast)
        t.start()
        return str(self.roast_id)

    def _run_roast(self):
        while not is_roast_complete():
            time.sleep(0.2)
            current_time = time.time() - self.roast_start_time
            temp = self.get_bean_temp()
            self.roast_temp_time.append([current_time, temp])
            print('{0:.2f}\t{1:.1f}'.format(current_time, temp))

    @staticmethod
    def get_bean_temp():
        bean_temp_lock.acquire()
        try:
            spi = busio.SPI(board.SCLK, MOSI=board.MOSI, MISO=board.MISO)
            cs = digitalio.DigitalInOut(board.D5)
            sensor = adafruit_max31865.MAX31865(spi, cs)
            return sensor.temperature
        finally:
            bean_temp_lock.release()
