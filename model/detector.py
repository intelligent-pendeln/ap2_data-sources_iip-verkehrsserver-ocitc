import json


class DetectorMeasureData:
    def __init__(self, vehicle, count, occ, speed):
        self.vehicle = vehicle
        self.count = count
        self.occ = occ
        self.speed = speed

    def to_dict(self):
        return {
            "vehicle": self.vehicle,
            "count": self.count,
            "occ": self.occ,
            "speed": self.speed,
        }

    def __str__(self):
        return (
            f"DetectorMeasureData(vehicle={self.vehicle}, count={self.count}, occ={self.occ}, speed={self.speed})"
        )


class DetectorMeasure:
    def __init__(self, detector_id, timestamp, cycle, detector_state, measure_data):
        self.detector_id = detector_id
        self.timestamp = timestamp
        self.cycle = cycle
        self.detector_state = detector_state
        self.measure_data = measure_data

    def toJSON(self):
        return json.dumps(self.to_dict(), default=str, indent=4)

    def to_dict(self):
        return {
            "detector_id": self.detector_id,
            "timestamp": self.timestamp,
            "cycle": self.cycle,
            "detector_state": self.detector_state,
            "measure_data": self.measure_data.to_dict(),
        }

    def __str__(self):
        return (
            f"DetectorMeasure(teu_id={self.detector_id}, timestamp={self.timestamp}, "
            f"cycle={self.cycle}, detector_state={self.detector_state}, "
            f"measure_data=[vehicle={self.measure_data.vehicle}, count={self.measure_data.count}, "
            f"occ={self.measure_data.occ}, speed={self.measure_data.speed}])"
        )
