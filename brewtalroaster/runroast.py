import threading
import time

from brewtalroaster.bean_temp_reader import get_bean_temp
from brewtalroaster.heat_controller import HeatController
from brewtalroaster.roast_detail import RoastDetail
from brewtalroaster.settings import BrewtalSettings
from brewtalroaster.temperature_predictor import TemperaturePredictor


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
        self.temp_predictor = TemperaturePredictor(0.5)
        self.near_target = False
        # We'll start by aiming 3 degrees lower to reduce the initial overshoot
        self.temp_offset = -3
        pass

    def start_roast(self):
        t = threading.Thread(target=self._run_roast)
        t.start()
        return str(self.roast_id)

    def _run_roast(self):
        while not is_roast_complete():
            time.sleep(0.1)

            current_time = time.time() - self.roast_start_time
            temp = get_bean_temp()
            actual_target_temp = self.roast_detail.current_target_temperature + self.temp_offset

            if temp >= actual_target_temp:
                self.near_target = True

            self.roast_detail.add_time_state(current_time, temp)
            self.temp_predictor.add_reading(current_time, temp)

            predicted_temp = self.temp_predictor.get_prediction(5)

            if predicted_temp >= actual_target_temp and HeatController.state != HeatController.FAN_ON:
                HeatController.fan_on()
                if self.near_target:
                    temp_difference = temp - actual_target_temp
                    self.temp_offset = (self.temp_offset * 5 - temp_difference) / 6
            elif predicted_temp < actual_target_temp and HeatController.state != HeatController.HEAT_ON:
                HeatController.heat_on()
                if self.near_target:
                    temp_difference = temp - actual_target_temp
                    self.temp_offset = (self.temp_offset * 5 - temp_difference) / 6

            print('{0:.2f}\t{1:.1f}\t{2:.1f}\t{3:.2f}'.format(current_time, temp, predicted_temp, self.temp_offset))
