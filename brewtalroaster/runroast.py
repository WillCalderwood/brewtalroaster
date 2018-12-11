import threading
import time

import jsonpickle as jsonpickle

from brewtalroaster.bean_temp_reader import BeanTempReader
from brewtalroaster.heat_controller import HeatController
from brewtalroaster.roast_detail import RoastDetail
from brewtalroaster.settings import BrewtalSettings
from brewtalroaster.temperature_predictor import TemperaturePredictor


class RunRoast:
    running_roast_detail = RoastDetail(None, 0)
    running_roast = None
    current_temp = 0
    last_update = time.time()

    @staticmethod
    def is_roast_complete():
        if RunRoast.running_roast is None or RunRoast.running_roast.is_terminated:
            return True
        return False

    def __init__(self, roast_id, start_temp):
        self.roast_start_time = time.time()

        self.roast_id = roast_id
        self.settings = BrewtalSettings.get()
        self.settings.current_roast_id = roast_id
        self.settings.last_update_time = self.roast_start_time
        self.settings.save()
        self.roast_detail = RoastDetail(roast_id, start_temp)
        self.temp_predictor = TemperaturePredictor(0.3)
        self.hit_target_temp = False
        self.temp_offset = 0
        self.next_offset_update = 0
        self.last_temperature = 0
        self.temp_was_dropping = False
        self.is_terminated = False
        RunRoast.running_roast = self
        RunRoast.running_roast_detail = self.roast_detail

    def start_roast(self):
        t = threading.Thread(target=self._run_roast)
        t.start()
        return str(self.roast_id)

    def trigger_drop(self):
        self.roast_detail.drop_occurred(time.time(), RunRoast.current_temp)
        return None

    def _run_roast(self):
        while not RunRoast.is_roast_complete():
            # time.sleep(0.1)

            RunRoast.current_temp = BeanTempReader.get_bean_temp()
            current_time = time.time()
            RunRoast.last_update = current_time
            actual_target_temp = self.roast_detail.current_target_temperature + self.temp_offset

            if 500 > RunRoast.current_temp > 0:
                self.roast_detail.add_time_state(current_time, RunRoast.current_temp)
                self.temp_predictor.add_reading(current_time, RunRoast.current_temp)
            elif HeatController.state != HeatController.FAN_ON:
                # If the reading looks like an error then we'll cut the heat
                HeatController.fan_on()
                continue

            # We'll take our predicted temp in 10 seconds as the assumed actual temp
            # to take account of lag in the temperature probe
            predicted_temp = self.temp_predictor.get_prediction(10)

            if RunRoast.current_temp >= self.roast_detail.current_target_temperature:
                if not self.hit_target_temp:
                    self.hit_target_temp = True
                    self.temp_offset = 0

                    # We use an offset to try to prevent us overshooting the target temperature
            # This will update depending on our temp relative to target
            if self.hit_target_temp and self.next_offset_update < current_time:
                temp_difference = RunRoast.current_temp - actual_target_temp
                self.temp_offset = min((self.temp_offset * 19 - temp_difference) / 20, 3)
                self.temp_offset = max(self.temp_offset, -3)
                self.next_offset_update = current_time + 1

            # If the temperature is dropping and our current temperature is less than our target temperature
            # then we'll set the actual target temp really high to force the heat on
            if predicted_temp < RunRoast.current_temp < self.roast_detail.current_target_temperature:
                actual_target_temp += 1000

                # If the temperature has just started dropping, then we'll store the current time and temperature
                # as a possible drop and wait for confirmation
                if not self.temp_was_dropping:
                    self.suspect_drop_time = current_time
                    self.suspect_drop_temp = RunRoast.current_temp

                self.temp_was_dropping = True

                # If we've dropped more than 6% degrees after hitting our target temp then we'll assume
                # we've dropped the beans in
                if self.roast_detail.drop_time == 0:
                    if RunRoast.current_temp < self.roast_detail.current_target_temperature * 0.94 and self.hit_target_temp:
                        self.roast_detail.drop_occurred(self.suspect_drop_time, self.suspect_drop_temp)
            else:
                self.temp_was_dropping = False

            state_change = ""

            if predicted_temp >= actual_target_temp and HeatController.state != HeatController.FAN_ON:
                HeatController.fan_on()
                state_change = "heat off"
            elif predicted_temp < actual_target_temp and HeatController.state != HeatController.HEAT_ON:
                HeatController.heat_on()
                state_change = "heat on"

            print('{0:.2f}\t{1:.1f}\t{2:.1f}\t{3:.2f}\t{4}\t{5}'
                  .format(current_time - self.roast_start_time, RunRoast.current_temp, predicted_temp,
                          self.temp_offset, actual_target_temp, state_change))
            self.last_temperature = RunRoast.current_temp

        HeatController.all_off()

    @classmethod
    def live_roast_data(cls, chart_from_time):
        try:
            chart_from_time_float = float(chart_from_time)
        except (ValueError, TypeError):
            chart_from_time_float = 0

        if time.time() - RunRoast.last_update > 1 or RunRoast.current_temp == 0:
            RunRoast.current_temp = BeanTempReader.get_bean_temp()

        if RunRoast.running_roast_detail.drop_time == 0:
            roast_time = "Not Started"
            drop_time = 0
            chart_data = []
        else:
            seconds = time.time() - RunRoast.running_roast_detail.drop_time
            m, s = divmod(seconds, 60)
            h, m = divmod(m, 60)
            roast_time = "%d:%02d:%02d" % (h, m, s)
            drop_time = RunRoast.running_roast_detail.drop_time
            chart_data = list()
            for value in RunRoast.running_roast_detail.time_state_list:
                if value.time + 0.1 >= chart_from_time_float:
                    chart_data.append(value)

        return """{{
        "current_temp": {0:.1f},
        "target_temp": {1:.1f},
        "roast_time": "{2}",
        "drop_time": "{3}",
        "time_temps": {4}
        }}""".format(
            RunRoast.current_temp,
            RunRoast.running_roast_detail.current_target_temperature,
            roast_time,
            drop_time,
            jsonpickle.encode(chart_data, unpicklable=False)
        )

    def set_target_temp(self, target_temp):
        self.roast_detail.current_target_temperature = int(target_temp)
        self.hit_target_temp = False
        # We'll aim slightly high to ensure we hit our target temperature
        self.temp_offset = target_temp * 0.03
