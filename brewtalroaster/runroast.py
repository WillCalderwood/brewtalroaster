import threading
import time

from brewtalroaster.bean_temp_reader import get_bean_temp
from brewtalroaster.heat_controller import HeatController
from brewtalroaster.roast_detail import RoastDetail
from brewtalroaster.settings import BrewtalSettings


def is_roast_complete():
    return False


class RunRoast:
    def __init__(self, roast_id):
        self.roast_start_time = time.time()

        self.roast_id = roast_id
        self.settings = BrewtalSettings.get()
        self.settings.current_roast_id = roast_id
        self.settings.last_update_time = self.roast_start_time
        self.settings.save()
        self.roast_detail = RoastDetail(roast_id)
        pass

    def start_roast(self):
        t = threading.Thread(target=self._run_roast)
        t.start()
        return str(self.roast_id)

    def _run_roast(self):
        while not is_roast_complete():
            time.sleep(0.2)

            current_time = time.time() - self.roast_start_time
            temp = get_bean_temp()

            self.roast_detail.add_time_state(current_time, temp)

            if temp > self.roast_detail.current_target_temperature:
                HeatController.fan_on()
            else:
                HeatController.heat_on()

            print('{0:.2f}\t{1:.1f}'.format(current_time, temp))
