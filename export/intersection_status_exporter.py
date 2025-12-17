import csv
import sqlite3
from time import sleep

from tqdm import tqdm

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from export.ocit_exporter_base import OCITExporterBase


class IntersectionStatusExporter(OCITExporterBase):

    def export_csv(self, filename, intersection_status_measure_list):
        with open(filename, mode="w", newline="") as csv_file:
            fieldnames = [
                "id",
                "timestamp",
                "state",
                "controlMode",
                "intersectionOnOff",
                "signalProgram",
                "ptOnOff",
                "itOnOff",
                "taOnOff",
                "priority",
            ]
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

            writer.writeheader()
            for intersection_status in intersection_status_measure_list:
                writer.writerow(
                    {
                        "id": intersection_status.intersection_id,
                        "timestamp": intersection_status.timestamp,
                        "state": intersection_status.state,
                        "controlMode": intersection_status.controlMode,
                        "intersectionOnOff": intersection_status.intersectionOnOff,
                        "signalProgram": intersection_status.signalProgram,
                        "ptOnOff": intersection_status.ptOnOff,
                        "itOnOff": intersection_status.itOnOff,
                        "taOnOff": intersection_status.taOnOff,
                        "priority": intersection_status.priority,
                    }
                )

    def export_sqlite(self, dbname, intersection_status_measure_list):
        conn = sqlite3.connect(dbname)
        c = conn.cursor()

        # Create table
        c.execute(
            f"CREATE TABLE IF NOT EXISTS {self.ocit_type} (id TEXT, timestamp TEXT, state TEXT, controlMode INTERGER, intersectionOnOff INTEGER, signalProgram INTERGER, ptOnOff INTERGER, itOnOff INTERGER, taOnOff INTERGER, priority INTERGER, PRIMARY KEY (id, timestamp, signalProgram))"
        )

        # Insert data
        for intersection_status in intersection_status_measure_list:
            try:
                c.execute(
                    f"INSERT INTO {self.ocit_type} VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        intersection_status.intersection_id,
                        intersection_status.timestamp,
                        intersection_status.state,
                        int(intersection_status.controlMode),
                        int(intersection_status.intersectionOnOff),
                        int(intersection_status.signalProgram),
                        int(intersection_status.ptOnOff),
                        int(intersection_status.itOnOff),
                        int(intersection_status.taOnOff),
                        int(intersection_status.priority)
                    )
                )
            except Exception as e:
                print("Unable to insert data into sqlite db. Skipping...", e)

        conn.commit()
        conn.close()

    def export_influx(self, config, intersection_status_measure_list):
        client = InfluxDBClient(
            url=config["influxdb_url"],
            token=config["influxdb_token"],
            org=config["influxdb_org"],
        )
        write_api = client.write_api(write_options=SYNCHRONOUS)

        data_points = []
        for i in tqdm(range(len(intersection_status_measure_list)), desc="Processing measures"):
            measure = intersection_status_measure_list[i]
            point = (Point(self.ocit_type)
                     .tag("id", measure.intersection_id)
                     .field("state", measure.state)
                     .field("controlMode", int(measure.controlMode))
                     .field("intersectionOnOff", int(measure.intersectionOnOff))
                     .field("signalProgram", int(measure.signalProgram))
                     .field("ptOnOff", int(measure.ptOnOff))
                     .field("itOnOff", int(measure.itOnOff))
                     .field("taOnOff", int(measure.taOnOff))
                     .field("priority", int(measure.priority))
                     .time(measure.timestamp, WritePrecision.MS))
            data_points.append(point)

        write_api.write(config["influxdb_bucket"],
                        config["influxdb_org"], data_points)
        client.close()
