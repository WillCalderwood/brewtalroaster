import errno
import logging
import os
import socket
import sys
import uuid

import RPi.GPIO
import flask

from brewtalroaster import bean_temp_reader
from brewtalroaster.heat_controller import HeatController
from brewtalroaster.roast_viewer import RoastViewer
from brewtalroaster.runroast import RunRoast
from brewtalroaster.settings import BrewtalSettings

app = flask.Flask(__name__)


@app.route('/ui')
def ui():
    file_to_send = flask.send_file("html/ui.html")
    return file_to_send


@app.route('/startroast')
def startroast():
    roast_id = uuid.uuid4().hex
    return RunRoast(roast_id).start_roast()


@app.route('/listroasts')
def listroasts():
    return RoastViewer.get_roast_list()


@app.route('/roastdetail')
def roastdetail():
    return RoastViewer.get_roast_detail(flask.request.args.get('roastid'))


@app.route('/liveroastdata')
def liveroastdata():
    return RunRoast.live_roast_data()


@app.route('/control')
def control():
    target_temp = flask.request.args.get('temp')
    if target_temp is not None:
        # If there is no roast running then we'll start a roast
        if RunRoast.is_roast_complete():
            roast_id = uuid.uuid4().hex
            RunRoast(roast_id, int(target_temp)).start_roast()

        RunRoast.running_roast.set_target_temp(int(target_temp))
        return '[ok]'

    state = flask.request.args.get('state')
    if state is not None:
        if state == 'off':
            RunRoast.running_roast_detail.current_target_temperature = 0
            if RunRoast.running_roast is not None:
                RunRoast.running_roast.is_terminated = True
            HeatController.all_off()
        elif state == 'fanon':
            RunRoast.running_roast_detail.current_target_temperature = 0
            HeatController.fan_on()
        return '[ok]'

    return '[ok]'


@app.route('/temp')
def get_temp():
    return "[" + str(bean_temp_reader.get_bean_temp()) + "]"


if __name__ == '__main__':
    print(sys.version_info)

    RPi.GPIO.setmode(RPi.GPIO.BCM)

    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)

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

    RoastViewer.base_url = 'http://' + ip + ':5000/'
    print('http://' + ip + ':5000/startroast')
    print('http://' + ip + ':5000/listroasts')
    print('http://' + ip + ':5000/roastdetail?roastid=live_roast')
    print('http://' + ip + ':5000/test2')
    print('http://' + ip + ':5000/ui')

    app.run('0.0.0.0', 5000, True)
