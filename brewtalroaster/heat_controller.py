import threading

import RPi.GPIO

gpio_heat_pin = 3
gpio_fan_pin = 2

heat_controller_lock = threading.Lock()


class HeatController:
    RPi.GPIO.setwarnings(False)
    RPi.GPIO.setmode(RPi.GPIO.BCM)
    RPi.GPIO.setup(gpio_heat_pin, RPi.GPIO.OUT)
    RPi.GPIO.output(gpio_heat_pin, RPi.GPIO.HIGH)
    RPi.GPIO.setup(gpio_fan_pin, RPi.GPIO.OUT)
    RPi.GPIO.output(gpio_fan_pin, RPi.GPIO.HIGH)

    @classmethod
    def fan_on(cls):
        heat_controller_lock.acquire()
        try:
            RPi.GPIO.output(gpio_fan_pin, RPi.GPIO.LOW)
            RPi.GPIO.output(gpio_heat_pin, RPi.GPIO.HIGH)
        finally:
            heat_controller_lock.release()

    @classmethod
    def heat_on(cls):
        heat_controller_lock.acquire()
        try:
            RPi.GPIO.output(gpio_heat_pin, RPi.GPIO.LOW)
            RPi.GPIO.output(gpio_fan_pin, RPi.GPIO.HIGH)
        finally:
            heat_controller_lock.release()

    @classmethod
    def all_off(cls):
        heat_controller_lock.acquire()
        try:
            RPi.GPIO.output(gpio_heat_pin, RPi.GPIO.HIGH)
            RPi.GPIO.output(gpio_fan_pin, RPi.GPIO.HIGH)
        finally:
            heat_controller_lock.release()
