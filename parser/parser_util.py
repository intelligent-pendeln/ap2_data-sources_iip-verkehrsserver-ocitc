from parser.teu_los_parser import TEULoSParser
from parser.intersection_status_parser import IntersectionStatusParser
from parser.subsection_los_parser import SubSectionLoSParser
from parser.detector_parser import DetectorParser


def get_parser(ocit_type):
    if ocit_type == "TrafficData_detector_currentValue":
        return DetectorParser()
    elif ocit_type == "TrafficData_detectorGroup_currentValue":
        return DetectorParser()
    elif ocit_type == "TrafficData_detectorGroup_calculatedValue":
        return TEULoSParser()
    elif ocit_type == "IntersectionStatus":
        return IntersectionStatusParser()
    elif ocit_type == "TrafficData_trafficSubSection__accumulatedValue":
        return SubSectionLoSParser()
    else:
        raise ValueError(f"Invalid or unsupported ocit type: {ocit_type}")
