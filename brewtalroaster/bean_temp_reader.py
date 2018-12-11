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
    _last_temp_read = 0

    @staticmethod
    def get_bean_temp():
        successfully_acquired = bean_temp_lock.acquire(False)
        if successfully_acquired:
            try:
                no_fault = False
                temperature = 0
                # We'll try to read the temperature 10 times. We're getting intermittent faults
                for i in range(10):
                    temperature = sensor.temperature
                    faults = sensor.fault
                    no_fault = True
                    for f in range(0, 5):
                        if faults[f]:
                            print('{0} temp sensor fault {1}'.format(str(int(time.time())), f))
                            no_fault = False

                    if no_fault:
                        if i > 0:
                            print('Read on attempt {0}'.format(i))
                        break

                if no_fault:
                    BeanTempReader._last_temp_read = temperature
                else:
                    return 500

            finally:
                bean_temp_lock.release()

        return BeanTempReader._last_temp_read
