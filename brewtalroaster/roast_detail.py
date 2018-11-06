from brewtalroaster.roast_time_state import RoastTimeState


class RoastDetail:
    def __init__(self, roast_id):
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
        self.roast_profile.append(RoastTimeState(0, 70))
        self.current_target_temperature = self.roast_profile[0].temp

    def add_time_state(self, time, temp):
        self.time_state_list.append(RoastTimeState(time, temp))
