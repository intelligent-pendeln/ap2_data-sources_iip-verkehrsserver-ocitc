import sqlite3
import json

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS


class DetectorMeasurement:
    def __init__(self, teu_id, timestamp, cycle, detector_state, vehicle, count, occ, speed):
        self.teu_id = teu_id
        self.timestamp = timestamp
        self.cycle = cycle
        self.detector_state = detector_state
        self.vehicle = vehicle
        self.count = count
        self.occ = occ
        self.speed = speed


influxdb_measurement = "TrafficData_detector_currentValue"

# Connect to SQLite database
sqlite_conn = sqlite3.connect("../data/TrafficData_detector_currentValue.db")
cursor = sqlite_conn.cursor()

with open("../config/influx_credentials.json") as credentials_file:
    config = json.load(credentials_file)


# Connect to InfluxDB
client = InfluxDBClient(
    url=config["influxdb_url"],
    token=config["influxdb_token"],
    org=config["influxdb_org"],
)
write_api = client.write_api(write_options=SYNCHRONOUS)

# Fetch and write data in batches
batch_size = 50000  # Adjust batch size as needed
offset = 0
while True:
    cursor.execute(
        f"SELECT * FROM TrafficData_detector_currentValue LIMIT {batch_size} OFFSET {offset}")
    print(f"Transferring rows {offset} to {offset + batch_size}")
    rows = cursor.fetchall()
    if not rows:
        break

    data_points = list()
    for row in rows:
        measure = DetectorMeasurement(
            teu_id=row[0],
            timestamp=row[1],
            cycle=row[2],
            detector_state=row[3],
            vehicle=row[4],
            count=row[5],
            occ=row[6],
            speed=row[7],
        )
        point = (
            Point(influxdb_measurement)
            .tag("id", measure.teu_id)
            .tag("vehicle", measure.vehicle)
            .field("cycle", int(measure.cycle))
            .field("detector_state", measure.detector_state)
            .field("count", int(measure.count))
            .field("occ", float(measure.occ))
            .field("speed", float(measure.speed))
            .time(measure.timestamp, WritePrecision.MS)
        )
        data_points.append(point)

    write_api.write(config["influxdb_bucket"],
                    config["influxdb_org"], data_points)

    offset += batch_size

sqlite_conn.close()
client.close()
