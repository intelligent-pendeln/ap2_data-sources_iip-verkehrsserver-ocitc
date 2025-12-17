import json
import argparse
from datetime import datetime


def get_credentials():
    with open("config/credentials.json") as credentials_file:
        credentials = json.load(credentials_file)

    return credentials


def get_influx_credentials():
    with open("config/influx_credentials.json") as credentials_file:
        credentials = json.load(credentials_file)

    return credentials


def get_ids_from_file(filename):
    with open(filename) as ids_file:
        ids = [line.strip() for line in ids_file.readlines()]

    return ids


def format_datetime_for_soap(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def parse_current_config_args():
    parser = argparse.ArgumentParser(
        description="Download the current values of an ocit-c object type."
    )
    parser.add_argument(
        "--ocit_type",
        type=str,
        required=True,
        help="Object type as a string like TrafficData_detectorGroup_currentValue",
    )
    parser.add_argument(
        "--output_format",
        type=str,
        required=True,
        help="Object format as a string like csv, influx, or sqlite.",
    )
    parser.add_argument(
        "--loop_interval",
        type=int,
        required=False,
        default=0,
        help="Starts programm with a loop each interval in minutes.",
    )
    args = parser.parse_args()

    return args.ocit_type, args.output_format, args.loop_interval


def parse_history_config_args():
    parser = argparse.ArgumentParser(
        description="Process ocitc object type history with start and end dates and intervals."
    )
    parser.add_argument(
        "--starttime",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M:%S"),
        required=True,
        help="Start date and time in the format YYYY-mm-DD HH:MM:SS",
    )
    parser.add_argument(
        "--endtime",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M:%S"),
        required=True,
        help="End date and time in the format YYYY-mm-DD HH:MM:SS",
    )
    parser.add_argument(
        "--interval",
        type=int,
        required=False,
        default=7,
        help="Interval length in days. Default is 7.",
    )
    parser.add_argument(
        "--ocit_type",
        type=str,
        required=True,
        help="Object type as a string like TrafficData_detectorGroup_currentValue",
    )
    parser.add_argument(
        "--id_file_path",
        type=str,
        required=True,
        help="Id file path like data/teu_ids.txt. One id per line.",
    )
    parser.add_argument(
        "--output_format",
        type=str,
        required=True,
        help="Object format as a string like csv, influx, or sqlite.",
    )
    args = parser.parse_args()

    return (
        args.starttime,
        args.endtime,
        args.interval,
        args.ocit_type,
        args.id_file_path,
        args.output_format,
    )
