class Intersection:
    def __init__(self, intersection_id, latitude, longitude):
        self.intersection_id = intersection_id
        self.latitude = latitude
        self.longitude = longitude

class IntersectionStatus:
    def __init__(
        self,
        intersection_id,
        timestamp,
        state,
        controlMode,
        intersectionOnOff,
        signalProgram,
        ptOnOff,
        itOnOff,
        taOnOff,
        priority,
    ):
        self.intersection_id = intersection_id
        self.timestamp = timestamp
        self.state = state
        self.controlMode = controlMode
        self.intersectionOnOff = intersectionOnOff
        self.signalProgram = signalProgram
        self.ptOnOff = ptOnOff
        self.itOnOff = itOnOff
        self.taOnOff = taOnOff
        self.priority = priority
