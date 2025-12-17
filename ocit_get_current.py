import time

import util
import api.ocit_api as api
import parser.response.ocit_soap_parser as ocit_soap_parser
import parser.parser_util as parser_util
import export.export_util as exporter_util


def get_current_data(ocit_type):
    response = api.ocit_inquire(util.get_credentials(), ocit_type)
    return ocit_soap_parser.ocit_current_soap2json(response)


def parse_data(ocit_type, data):
    parser = parser_util.get_parser(ocit_type)
    return parser.parse_current(data)


def export_data(result, ocit_type, output_format):
    if output_format == "csv":
        try:
            exporter_util.export_csv(result, ocit_type)
        except Exception as e:
            print(f"Error while writing data to {ocit_type}.csv", e)

    elif output_format == "influx":
        try:
            credentials = util.get_influx_credentials()
            exporter_util.export_influx(result, credentials, ocit_type)
        except Exception as e:
            print(f"Error while writing data to {ocit_type} influx", e)

    elif output_format == "sqlite":
        try:
            exporter_util.export_sqlite(result, ocit_type)
        except Exception as e:
            print(f"Error while writing data{ocit_type} to {output_format}.db", e)


def current_once(ocit_type, output_format):
    print(f"Downloading current data for {ocit_type} as {output_format}.")

    response = get_current_data(ocit_type)
    result = parse_data(ocit_type, response)
    export_data(result, ocit_type, output_format)


def current_loop(ocit_type, output_format, interval_minutes):
    stop = False
    while not stop:
        try:
            current_once(ocit_type, output_format)
        except KeyboardInterrupt:
            print("Aborting.")
            stop = True
        except Exception as e:
            print("Error while downloading ocit data", e)
        finally:
            if not stop:
                print(f"Next download in {interval_minutes} minutes.")
                time.sleep(interval_minutes * 60)


def main():
    ocit_type, output_format, interval = (
        "TrafficData_detector_currentValue",
        "csv",
        0,
    )  # util.parse_current_config_args()
    if interval > 0:
        current_loop(ocit_type, output_format, interval)
    else:
        try:
            current_once(ocit_type, output_format)
        except Exception as e:
            print("Error while downloading ocit data", e)


if __name__ == "__main__":
    main()
