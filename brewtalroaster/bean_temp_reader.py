import threading

import adafruit_max31865
import board
import busio
import digitalio

# The sensor is not thread safe, so it needs locking while being read
bean_temp_lock = threading.Lock()

# Set up the sensor ready for reading
spi = busio.SPI(board.SCLK, MOSI=board.MOSI, MISO=board.MISO)
cs = digitalio.DigitalInOut(board.D5)
sensor = adafruit_max31865.MAX31865(spi, cs, wires=3)


class BeanTempReader:
    _last_temp_read = 0

    @staticmethod
    def get_bean_temp():
        successfully_acquired = bean_temp_lock.acquire(False)
        if successfully_acquired:
            try:
                BeanTempReader._last_temp_read = sensor.temperature
            finally:
                bean_temp_lock.release()

        return BeanTempReader._last_temp_read
