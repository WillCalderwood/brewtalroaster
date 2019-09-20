import threading
import time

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
    error_count = 0

    @staticmethod
    def get_bean_temp():
        bean_temp_lock.acquire()
        try:
            temperature = sensor.temperature
            faults = sensor.fault
            no_fault = True
            for f in range(0, 6):
                if faults[f]:
                    print('{0} temp sensor fault {1}'.format(str(int(time.time())), f))
                    no_fault = False

            if no_fault:
                return temperature
            else:
                return 500

        finally:
            bean_temp_lock.release()
