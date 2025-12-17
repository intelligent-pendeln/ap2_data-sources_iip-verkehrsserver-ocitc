import csv
import sqlite3

from tqdm import tqdm

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from export.ocit_exporter_base import OCITExporterBase


class TEULoSExporter(OCITExporterBase):

    def export_csv(self, filename, teu_los_measure_list):
        with open(filename, mode="w", newline="") as csv_file:
            fieldnames = ["id", "timestamp", "cycle", "los"]
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

            writer.writeheader()
            for teu_los_measure in teu_los_measure_list:
                writer.writerow(
                    {
                        "id": teu_los_measure.teu_id,
                        "timestamp": teu_los_measure.timestamp,
                        "cycle": int(teu_los_measure.cycle),
                        "los": int(teu_los_measure.los),
                    }
                )

    # TODO: Maybe split create table and insert data into two methods
    def export_sqlite(self, dbname, teu_los_measure_list):
        conn = sqlite3.connect(dbname)
        c = conn.cursor()

        # Create table
        c.execute(
            f"CREATE TABLE IF NOT EXISTS {self.ocit_type} (id TEXT, timestamp TEXT, cycle INTEGER, los INTEGER, PRIMARY KEY (id, timestamp))"
        )

        # Insert data
        for teu_los_measure in teu_los_measure_list:
            try:
                c.execute(
                    f"INSERT INTO {self.ocit_type} VALUES (?, ?, ?, ?)",
                    (
                        teu_los_measure.teu_id,
                        teu_los_measure.timestamp,
                        int(teu_los_measure.cycle),
                        int(teu_los_measure.los),
                    ),
                )
            except Exception as e:
                print("Unable to insert data into sqlite db. Skipping.", e)
                print("Data:", teu_los_measure.__str__())
        conn.commit()
        conn.close()

    # TODO: Maybe write in batches
    def export_influx(self, config, teu_los_measure_list):
        client = InfluxDBClient(
            url=config["influxdb_url"],
            token=config["influxdb_token"],
            org=config["influxdb_org"],
        )
        write_api = client.write_api(write_options=SYNCHRONOUS)

        data_points = []
        for i in tqdm(range(len(teu_los_measure_list)), desc="Processing measures"):
            measure = teu_los_measure_list[i]
            point = (
                Point(self.ocit_type)
                .tag("id", measure.teu_id)
                .field("cycle", int(measure.cycle))
                .field("los", int(measure.los))
                .time(measure.timestamp, WritePrecision.MS)
            )
            data_points.append(point)

        write_api.write(config["influxdb_bucket"],
                        config["influxdb_org"], data_points)

        client.close()
