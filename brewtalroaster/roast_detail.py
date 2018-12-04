import os
from datetime import datetime
from pathlib import Path

import jsonpickle

from brewtalroaster.roast_time_state import RoastTimeState


class RoastDetail:
    def __init__(self, roast_id, start_temp):
        jsonpickle.set_encoder_options('simplejson', sort_keys=False, indent=0)
        self.roast_id = roast_id

        self.start_time = 0

        self.drop_time = 0
        self.drop_temp = 0
        self.drop_bottom_temp = 0

        self.first_crack_time = 0
        self.first_crack_temp = 0

        self.second_crack_time = 0
        self.second_crack_temp = 0

        self.stop_roast_time = 0
        self.stop_roast_temp = 0

        self.max_temp = 0

        self.time_state_list = list()

        self.roast_profile = list()
        self.roast_profile.append(RoastTimeState(0, 0))
        self.current_target_temperature = start_temp
        self._next_chart_data_update = 0
        self.filename = datetime.now().isoformat()[0:19].replace(':', '') + '.json'

    def add_time_state(self, time, temp):
        if time > self._next_chart_data_update:
            self._next_chart_data_update = round(time) + 1
            state = RoastTimeState(time, temp)
            self.time_state_list.append(state)
            self._save_state()

    def _save_state(self):
        file_path = Path(os.path.expanduser("~/Brewtal/Roasts/" + self.filename))
        file = open(str(file_path), "w", encoding="utf-8")
        file_content = jsonpickle.encode(self)
        file.write(file_content)
        file.close()

    def drop_occurred(self, drop_time, drop_temp):
        self.drop_time = drop_time
        self.drop_temp = drop_temp
        while len(self.time_state_list) > 0 and self.time_state_list[0].time < self.drop_time:
            self.time_state_list.pop(0)
