import sqlite3
import json

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS


class IntersectionStatusMeasurement:
    def __init__(
        self,
        intersection_id,
        timestamp,
        state,
        controlMode,
        intersectionOnOff,
        signalProgram,
        ptOnOff,
        itOnOff,
        taOnOff,
        priority,
    ):
        self.intersection_id = intersection_id
        self.timestamp = timestamp
        self.state = state
        self.controlMode = controlMode
        self.intersectionOnOff = intersectionOnOff
        self.signalProgram = signalProgram
        self.ptOnOff = ptOnOff
        self.itOnOff = itOnOff
        self.taOnOff = taOnOff
        self.priority = priority


influxdb_measurement = "IntersectionStatus"

# Connect to SQLite database
sqlite_conn = sqlite3.connect("../data/IntersectionStatus.db")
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
        f"SELECT * FROM IntersectionStatus LIMIT {batch_size} OFFSET {offset}"
    )
    print(f"Transferring rows {offset} to {offset + batch_size}")
    rows = cursor.fetchall()
    if not rows:
        break

    data_points = list()
    for row in rows:
        measure = IntersectionStatusMeasurement(
            intersection_id=row[0],
            timestamp=row[1],
            state=row[2],
            controlMode=row[3],
            intersectionOnOff=row[4],
            signalProgram=row[5],
            ptOnOff=row[6],
            itOnOff=row[7],
            taOnOff=row[8],
            priority=row[9],
        )

        point = (
            Point(influxdb_measurement)
            .tag("id", measure.intersection_id)
            .field("state", measure.state)
            .field("controlMode", int(measure.controlMode))
            .field("intersectionOnOff", int(measure.intersectionOnOff))
            .field("signalProgram", int(measure.signalProgram))
            .field("ptOnOff", int(measure.ptOnOff))
            .field("itOnOff", int(measure.itOnOff))
            .field("taOnOff", int(measure.taOnOff))
            .field("priority", int(measure.priority))
            .time(measure.timestamp, WritePrecision.MS)
        )
        data_points.append(point)

    write_api.write(config["influxdb_bucket"], config["influxdb_org"], data_points)

    offset += batch_size

sqlite_conn.close()
client.close()
