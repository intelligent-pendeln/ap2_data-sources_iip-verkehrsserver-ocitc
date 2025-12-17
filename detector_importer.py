from datetime import datetime

from influxdb_client import InfluxDBClient

from export.detector_exporter import DetectorExporter
from util import get_influx_credentials
from model.detector import DetectorMeasure, DetectorMeasureData
from config.history_config import create_download_intervals


ocit_type = "TrafficData_detectorGroup_currentValue"

class DetectorImporter:

    def import_influx(self, config, ocit_type, start_time, end_time):
        client = InfluxDBClient(
            url=config["influxdb_url"],
            token=config["influxdb_token"],
            org=config["influxdb_org"],
        )

        read_api = client.query_api()
        query = f'from(bucket: "{config["influxdb_bucket"]}") |> range(start: {start_time}, stop: {end_time}) |> filter(fn: (r) => r["_measurement"] == "{ocit_type}")'
        result = read_api.query(query)

        all_measures = {}
        for i, table in enumerate(result):
            for record in table.records:
                try:
                    detector_id = record.values["id"]
                    detector_timestamp = record.values["_time"]
                    cache_id = f"{detector_id}_{detector_timestamp}".replace(" ", "")
                    detector_measure = None
                    if cache_id in all_measures:
                        detector_measure = all_measures[cache_id]
                    else:
                        detector_measure = DetectorMeasure(
                            detector_id=record.values["id"],
                            timestamp=record.values["_time"],
                            cycle=0,
                            detector_state="",
                            measure_data=DetectorMeasureData(
                                vehicle=record.values["vehicle"],
                                count=0,
                                occ=0,
                                speed=0.0,
                            ),
                        )
                        all_measures[cache_id] = detector_measure

                    if record.values["_field"] == "count":
                        detector_measure.measure_data.count = record.values["_value"]
                    elif record.values["_field"] == "occ":
                        detector_measure.measure_data.occ = record.values["_value"]
                    elif record.values["_field"] == "speed":
                        detector_measure.measure_data.speed = record.values["_value"]
                    elif record.values["_field"] == "cycle":
                        detector_measure.cycle = record.values["_value"]
                    elif record.values["_field"] == "detector_state":
                        detector_measure.detector_state = record.values["_value"]

                    all_measures[cache_id] = detector_measure
                except Exception as e:
                    print("Unable to process record. Skipping.", e)
                    print("Record:", record.values)

        print(f"Processed {len(all_measures.values())} detector measures.")
        return all_measures.values()


def main():
    credentials = get_influx_credentials()

    importer = DetectorImporter()
    download_intervals = create_download_intervals(
        datetime(2024, 1, 1, 0, 0, 0),
        datetime(2024, 2, 29, 23, 59, 59),
        1,
        ["all"],
    )

    for download_interval in download_intervals:
        print("Downloading data for interval:", download_interval.__str__())
        detector_measures = importer.import_influx(
            credentials,
            ocit_type,
            download_interval.starttime.isoformat() + "Z",
            download_interval.endtime.isoformat() + "Z",
        )

        exporter = DetectorExporter(ocit_type)
        exporter.export_sqlite(
            f"data/{ocit_type}.db", detector_measures
        )


def test():
    credentials = get_influx_credentials()

    importer = DetectorImporter()
    detector_measures = importer.import_influx(
        credentials,
        ocit_type,
        "2024-01-01T00:00:00Z",
        "2024-01-01T23:59:59Z",
    )

    for detector_measure in detector_measures:
        print(detector_measure)


if __name__ == "__main__":
    main()
