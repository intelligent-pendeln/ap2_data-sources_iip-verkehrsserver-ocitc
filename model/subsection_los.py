class SubSectionLoS:
    def __init__(self, subsection_id, timestamp, los, predictedLos, travelTime, normalizedTravelTime, predictedTravelTime):
        self.subsection_id = subsection_id
        self.timestamp = timestamp
        self.los = los
        self.predictedLos = predictedLos
        self.travelTime = travelTime
        self.normalizedTravelTime = normalizedTravelTime
        self.predictedTravelTime = predictedTravelTime
