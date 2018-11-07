import errno
import os
import socket
import sys
import uuid

import RPi.GPIO
import flask

from brewtalroaster import heat_controller, bean_temp_reader
from brewtalroaster.runroast import RunRoast
from brewtalroaster.settings import BrewtalSettings

app = flask.Flask(__name__)


@app.route('/startroast')
def startroast():
    roast_id = uuid.uuid4().hex
    return RunRoast(roast_id).start_roast()


@app.route('/control')
def heat_control():
    if flask.request.args.get('state') == 'heaton':
        heat_controller.HeatController.heat_on()
        return 'Heat On'
    elif flask.request.args.get('state') == 'fanon':
        heat_controller.HeatController.fan_on()
        return 'Heat Off'
    elif flask.request.args.get('state') == 'alloff':
        heat_controller.HeatController.all_off()
        return 'All off'
    else:
        return 'Unknown Command'


@app.route('/temp')
def get_temp():
    return str(bean_temp_reader.get_bean_temp()) + "°C"


if __name__ == '__main__':
    print(sys.version_info)

    RPi.GPIO.setmode(RPi.GPIO.BCM)

    try:
        os.makedirs(os.path.expanduser("~/Brewtal"))
    except OSError as e:
        if e.errno != errno.EEXIST:
            raise
    try:
        os.makedirs(os.path.expanduser("~/Brewtal/Roasts"))
    except OSError as e:
        if e.errno != errno.EEXIST:
            raise

    BrewtalSettings.get()

    ip = (([ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if not ip.startswith("127.")] or [
        [(s.connect(("8.8.8.8", 53)), s.getsockname()[0], s.close()) for s in
         [socket.socket(socket.AF_INET, socket.SOCK_DGRAM)]][0][1]]) + ["no IP found"])[0]

    print('http://' + ip + ':5000/control?state=alloff')
    print('http://' + ip + ':5000/control?state=heaton')
    print('http://' + ip + ':5000/control?state=fanon')
    print('http://' + ip + ':5000/startroast')

    app.run('0.0.0.0', 5000, True)
