from export.teu_los_exporter import TEULoSExporter
from export.intersection_status_exporter import IntersectionStatusExporter
from export.subsection_los_exporter import SubSectionLoSExporter
from export.detector_exporter import DetectorExporter


def get_exporter(ocit_type):
    if ocit_type == "TrafficData_detector_currentValue":
        return DetectorExporter(ocit_type)
    elif ocit_type == "TrafficData_detectorGroup_currentValue":
        return DetectorExporter(ocit_type)
    elif ocit_type == "TrafficData_detectorGroup_calculatedValue":
        return TEULoSExporter(ocit_type)
    elif ocit_type == "IntersectionStatus":
        return IntersectionStatusExporter(ocit_type)
    elif ocit_type == "TrafficData_trafficSubSection__accumulatedValue":
        return SubSectionLoSExporter(ocit_type)
    else:
        raise ValueError(f"Invalid or unsupported ocit type: {ocit_type}")


def export_csv(result, ocit_type):
    exporter = get_exporter(ocit_type)
    exporter.export_csv(f"data/{ocit_type}.csv", result)


def export_influx(result, credentials, ocit_type):
    exporter = get_exporter(ocit_type)
    exporter.export_influx(credentials, result)


def export_sqlite(result, ocit_type):
    exporter = get_exporter(ocit_type)
    exporter.export_sqlite(f"data/{ocit_type}.db", result)
