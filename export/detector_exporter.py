import csv
import sqlite3

from tqdm import tqdm

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from export.ocit_exporter_base import OCITExporterBase


class DetectorExporter(OCITExporterBase):

    def export_csv(self, filename, detector_measure_list):
        with open(filename, mode="w", newline="") as csv_file:
            fieldnames = [
                "id",
                "timestamp",
                "cycle",
                "detector_state",
                "vehicle",
                "count",
                "occ",
                "speed",
            ]
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

            writer.writeheader()
            for detector_measure in detector_measure_list:
                writer.writerow(
                    {
                        "id": detector_measure.detector_id,
                        "timestamp": detector_measure.timestamp,
                        "cycle": detector_measure.cycle,
                        "detector_state": detector_measure.detector_state,
                        "vehicle": detector_measure.measure_data.vehicle,
                        "count": detector_measure.measure_data.count,
                        "occ": detector_measure.measure_data.occ,
                        "speed": detector_measure.measure_data.speed,
                    }
                )

    def export_sqlite(self, dbname, detector_measure_list):
        conn = sqlite3.connect(dbname)
        c = conn.cursor()

        # Create table
        c.execute(
            f"CREATE TABLE IF NOT EXISTS {self.ocit_type} (id TEXT, timestamp TEXT, cycle INTEGER, detector_state TEXT, vehicle TEXT, count INTEGER, occ REAL, speed REAL, PRIMARY KEY (id, timestamp, vehicle))"
        )

        # Insert data
        for detector_measure in detector_measure_list:
            try:
                c.execute(
                    f"INSERT INTO {self.ocit_type} VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        detector_measure.detector_id,
                        detector_measure.timestamp,
                        int(detector_measure.cycle),
                        detector_measure.detector_state,
                        detector_measure.measure_data.vehicle,
                        int(detector_measure.measure_data.count),
                        float(detector_measure.measure_data.occ),
                        float(detector_measure.measure_data.speed),
                    ),
                )
            except Exception as e:
                print("Unable to insert data into sqlite db. Skipping.", e)
                print("Data:", detector_measure.__str__())
        conn.commit()
        conn.close()

    # TODO: Maybe write in batches
    def export_influx(self, config, detector_measure_list):
        client = InfluxDBClient(
            url=config["influxdb_url"],
            token=config["influxdb_token"],
            org=config["influxdb_org"],
        )
        write_api = client.write_api(write_options=SYNCHRONOUS)

        data_points = []
        for i in tqdm(range(len(detector_measure_list)), desc="Processing measures"):
            measure = detector_measure_list[i]
            point = (
                Point(self.ocit_type)
                .tag("id", measure.detector_id)
                .tag("vehicle", measure.measure_data.vehicle)
                .field("count", int(measure.measure_data.count))
                .field("occ", float(measure.measure_data.occ))
                .field("speed", float(measure.measure_data.speed))
                .field("cycle", int(measure.cycle))
                .field("detector_state", measure.detector_state)
                .time(measure.timestamp, WritePrecision.MS)
            )
            data_points.append(point)

        write_api.write(config["influxdb_bucket"], config["influxdb_org"], data_points)

        client.close()
