import threading

import RPi.GPIO

GPIO_HEAT_PIN = 3
GPIO_FAN_PIN = 2


class HeatController:
    _heat_controller_lock = threading.Lock()

    RPi.GPIO.setwarnings(False)
    RPi.GPIO.setmode(RPi.GPIO.BCM)
    RPi.GPIO.setup(GPIO_HEAT_PIN, RPi.GPIO.OUT)
    RPi.GPIO.output(GPIO_HEAT_PIN, RPi.GPIO.HIGH)
    RPi.GPIO.setup(GPIO_FAN_PIN, RPi.GPIO.OUT)
    RPi.GPIO.output(GPIO_FAN_PIN, RPi.GPIO.HIGH)

    FAN_ON = 'fan_on'
    HEAT_ON = 'heat_on'
    ALL_OFF = 'all_off'

    state = ALL_OFF

    @classmethod
    def fan_on(cls):
        HeatController._heat_controller_lock.acquire()
        try:
            RPi.GPIO.output(GPIO_FAN_PIN, RPi.GPIO.LOW)
            RPi.GPIO.output(GPIO_HEAT_PIN, RPi.GPIO.HIGH)
            HeatController.state = HeatController.FAN_ON
        finally:
            HeatController._heat_controller_lock.release()

    @classmethod
    def heat_on(cls):
        HeatController._heat_controller_lock.acquire()
        try:
            RPi.GPIO.output(GPIO_HEAT_PIN, RPi.GPIO.LOW)
            RPi.GPIO.output(GPIO_FAN_PIN, RPi.GPIO.HIGH)
            HeatController.state = HeatController.HEAT_ON
        finally:
            HeatController._heat_controller_lock.release()

    @classmethod
    def all_off(cls):
        HeatController._heat_controller_lock.acquire()
        try:
            RPi.GPIO.output(GPIO_HEAT_PIN, RPi.GPIO.HIGH)
            RPi.GPIO.output(GPIO_FAN_PIN, RPi.GPIO.HIGH)
            HeatController.state = HeatController.ALL_OFF
        finally:
            HeatController._heat_controller_lock.release()
