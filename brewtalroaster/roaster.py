import errno
import os
import socket
import threading
import time
import uuid
import RPi.GPIO
import flask
import sys

from brewtalroaster.runroast import RunRoast
from brewtalroaster.settings import BrewtalSettings

app = flask.Flask(__name__)


@app.route('/startroast')
def startroast():
    roast_id = uuid.uuid4().hex
    return RunRoast(roast_id).start_roast()

@app.route('/led')
def led_control():
    if flask.request.args.get('state') == 'on':
        RPi.GPIO.output(21, RPi.GPIO.HIGH)
        return 'on'
    else:
        RPi.GPIO.output(21, RPi.GPIO.LOW)
        return 'off'


@app.route('/temp')
def get_temp():
    return str(RunRoast.get_bean_temp()) + "°C"


if __name__ == '__main__':
    print(sys.version_info)

    RPi.GPIO.setmode(RPi.GPIO.BCM)
    RPi.GPIO.setup(21, RPi.GPIO.OUT)

    try:
        os.makedirs(os.path.expanduser("~/Brewtal"))
    except OSError as e:
        if e.errno != errno.EEXIST:
            raise

    BrewtalSettings.get()

    ip = (([ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if not ip.startswith("127.")] or [
        [(s.connect(("8.8.8.8", 53)), s.getsockname()[0], s.close()) for s in
         [socket.socket(socket.AF_INET, socket.SOCK_DGRAM)]][0][1]]) + ["no IP found"])[0]

    print('http://' + ip + ':5000/startroast')

    app.run('0.0.0.0', 5000, True)
