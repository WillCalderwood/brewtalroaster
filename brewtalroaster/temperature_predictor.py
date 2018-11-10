from brewtalroaster.roast_time_state import RoastTimeState


class TemperaturePredictor:
    def __init__(self, seconds_to_use=1):
        self.seconds_to_use = seconds_to_use
        self.time_states = list()

    def add_reading(self, time, temp):
        self.time_states.append(RoastTimeState(time, temp))

    def get_prediction(self, seconds_ahead):
        if len(self.time_states) == 0:
            return 0

        newest_state = self.time_states[len(self.time_states) - 1]

        while self.time_states[0].time < newest_state.time - self.seconds_to_use \
                and len(self.time_states) > 2:
            self.time_states.pop(0)

        oldest_state = self.time_states[0]
        time_difference = newest_state.time - oldest_state.time
        if time_difference == 0:
            return newest_state.temp

        temp_difference = newest_state.temp - oldest_state.temp
        change_per_second = temp_difference / time_difference
        return newest_state.temp + (change_per_second * seconds_ahead)
