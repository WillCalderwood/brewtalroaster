import os
from datetime import datetime
from pathlib import Path

import jsonpickle

from brewtalroaster.runroast import RunRoast


class RoastViewer:
    def __init__(self):
        pass

    base_url = ""
    LIVE_ROAST = 'live_roast'

    @staticmethod
    def get_roast_list():
        path = Path(os.path.expanduser("~/Brewtal/Roasts/"))
        result_string = "<html>"
        for f in sorted(os.listdir(str(path)), reverse=True):
            if os.path.isfile(os.path.join(str(path), f)):
                date_string = f.replace('.json', '')
                as_datetime = datetime.strptime(date_string, "%Y-%m-%dT%H%M%S")
                # noinspection SpellCheckingInspection
                result_string += '<a href="' + RoastViewer.base_url + 'roastdetail?roastid=' + date_string + '">' + str(
                    as_datetime) + '</a><br>\r\n'
        result_string += "</html>"

        return str(result_string)

    @classmethod
    def get_roast_detail(cls, roastid):
        if roastid == RoastViewer.LIVE_ROAST:
            json_text = jsonpickle.encode(RunRoast.running_roast_detail)
        else:
            detail_file = Path(os.path.expanduser("~/Brewtal/Roasts/" + roastid + ".json"))
            file = open(str(detail_file), "r", encoding="utf-8")
            json_text = file.read()
            file.close()
        return json_text
