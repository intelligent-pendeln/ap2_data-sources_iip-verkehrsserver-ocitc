import time

import util
import api.ocit_api as api
import parser.response.ocit_soap_parser as ocit_soap_parser
import export.export_util as exporter_util
import parser.parser_util as parser_util
from config.history_config import create_download_intervals


def ocit_history_data(ocit_type, download_intervals, output_format):
    soap_client = api.get_client_with_wsdl_cache("config/zeep_cache.db")

    for i, download_interval in enumerate(download_intervals):
        history_config = {
            "objectId": download_interval.teu_id,
            "startTime": util.format_datetime_for_soap(download_interval.starttime),
            "endTime": util.format_datetime_for_soap(download_interval.endtime),
        }

        print(
            f"({i+1} of {(len(download_intervals))}) Downloading data for id: {history_config['objectId']} from {history_config['startTime']} to {history_config['endTime']} ...")
        t_start = time.time()

        result = get_history_data_with_config(
            ocit_type, history_config, soap_client)

        t_end = time.time()
        print(
            "Completed in "
            + str(int(t_end - t_start))
            + " seconds. Found "
            + str(len(result))
            + " data points."
        )

        export_data(result, ocit_type, output_format)


def get_history_data_with_config(ocit_type, history_config, soap_client):
    soap_response = api.ocit_get(util.get_credentials(),
                                 ocit_type, history_config, soap_client)
    response = ocit_soap_parser.ocit_history_soap2json(soap_response)
    parser = parser_util.get_parser(ocit_type)
    return parser.parse_current(response)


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
            print(
                f"Error while writing data{ocit_type} to {output_format}.db", e)


def main():
    start_time, end_time, interval, ocit_type, id_file_path, output_format = util.parse_history_config_args()
    print(f"Downloading historic data for {ocit_type} as {output_format}.")

    try:
        download_intervals = create_download_intervals(
            start_time, end_time, interval, util.get_ids_from_file(id_file_path))
        ocit_history_data(ocit_type, download_intervals, output_format)
    except KeyboardInterrupt:
        print("Aborting.")
    except Exception as e:
        print("Error while downloading ocit data", e)


if __name__ == "__main__":
    main()
