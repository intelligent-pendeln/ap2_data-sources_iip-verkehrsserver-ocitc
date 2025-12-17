import csv
import sqlite3

from tqdm import tqdm
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from export.ocit_exporter_base import OCITExporterBase


class SubSectionLoSExporter(OCITExporterBase):

    def export_csv(self, filename, subsection_los_measure_list):
        with open(filename, mode="w", newline="") as csv_file:
            fieldnames = ["id", "timestamp", "los", "predictedLos",
                          "travelTime", "normalizedTravelTime", "predictedTravelTime"]
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

            writer.writeheader()
            for measure in subsection_los_measure_list:
                writer.writerow(
                    {
                        "id": measure.subsection_id,
                        "timestamp": measure.timestamp,
                        "los": int(measure.los),
                        "predictedLos": int(measure.predictedLos),
                        "travelTime": int(measure.travelTime),
                        "normalizedTravelTime": float(measure.normalizedTravelTime),
                        "predictedTravelTime": int(measure.predictedTravelTime)
                    }
                )

    # TODO: Maybe split create table and insert data into two methods
    def export_sqlite(self, dbname, subsection_los_measure_list):
        conn = sqlite3.connect(dbname)
        c = conn.cursor()

        # Create table
        c.execute(
            f"CREATE TABLE IF NOT EXISTS {self.ocit_type} (id TEXT, timestamp TEXT, los INTEGER, predictedLos INTEGER, travelTime INTEGER, normalizedTravelTime REAL, predictedTravelTime INTEGER, PRIMARY KEY (id, timestamp))"
        )

        # Insert data
        for measure in subsection_los_measure_list:
            try:
                c.execute(
                    f"INSERT INTO {self.ocit_type} VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        measure.subsection_id,
                        measure.timestamp,
                        int(measure.los),
                        int(measure.predictedLos),
                        int(measure.travelTime),
                        float(measure.normalizedTravelTime),
                        int(measure.predictedTravelTime)
                    ),
                )
            except Exception as e:
                print("Unable to insert data into sqlite db. Skipping.", e)
                print("Data:", measure.__str__())
        conn.commit()
        conn.close()

    #TODO: Maybe write in batches
    def export_influx(self, config, subsection_los_measure_list):
        client = InfluxDBClient(
            url=config["influxdb_url"],
            token=config["influxdb_token"],
            org=config["influxdb_org"],
        )
        write_api = client.write_api(write_options=SYNCHRONOUS)

        data_points = []
        for i in tqdm(range(len(subsection_los_measure_list)), desc="Processing measures"):
            measure = subsection_los_measure_list[i]
            point = (Point(self.ocit_type)
                     .tag("id", measure.subsection_id)
                     .field("los", int(measure.los))
                     .field("predictedLos", int(measure.predictedLos))
                     .field("travelTime", int(measure.travelTime))
                     .field("normalizedTravelTime", float(measure.normalizedTravelTime))
                     .field("predictedTravelTime", int(measure.predictedTravelTime))
                     .time(measure.timestamp, WritePrecision.MS))
            data_points.append(point)

        write_api.write(config["influxdb_bucket"],
                        config["influxdb_org"], data_points)
        client.close()
