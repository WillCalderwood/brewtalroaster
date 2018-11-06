import json
import os
from pathlib import Path


class BrewtalSettings:
    def __init__(self, json_def):
        if json_def is not None:
            self.__dict__ = json.loads(json_def)
        pass

    @classmethod
    def get(cls):
        settings_file = Path(os.path.expanduser("~/Brewtal/settings.json"))
        if settings_file.is_file():
            file = open(str(settings_file), "r", encoding="utf-8")
            json_text = file.read()
            file.close()
            return BrewtalSettings(json_text)
        else:
            settings = BrewtalSettings(None)
            settings.save()
            return settings

    def save(self):
        settings_file = Path(os.path.expanduser("~/Brewtal/settings.json"))
        file = open(str(settings_file), "w", encoding="utf-8")
        file_content = json.dumps(self.__dict__)
        file.write(file_content)
        file.close()
