import datetime
from core.skill import Skill

class TimeSkill(Skill):
    @property
    def name(self):
        return "time_skill"

    def get_tools(self):
        return [{
            "type": "function",
            "function": {
                "name": "get_time",
                "description": "Returns the current local time."
            }
        }]

    def get_functions(self):
        return {"get_time": self.get_time}

    def get_time(self):
        # Returns time in 12-hour format (e.g., 04:05 PM)
        return datetime.datetime.now().strftime("%I:%M %p")