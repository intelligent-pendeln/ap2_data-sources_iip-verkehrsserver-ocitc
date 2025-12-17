import csv
from datetime import timedelta

import util


class DownloadInterval:
    def __init__(self, teu_id, starttime, endtime):
        self.teu_id = teu_id
        self.starttime = starttime
        self.endtime = endtime

    def __str__(self):
        return f"DownloadInterval(teu_id={self.teu_id}, starttime={self.starttime.isoformat()}, endtime={self.endtime.isoformat()})"


def create_download_intervals(start, end, interval_in_days, ids):
    download_intervals = []

    datetime_start = start
    datetime_end = end

    # Init the first interval
    interval_start = datetime_start
    interval_end = datetime_start + \
        timedelta(days=interval_in_days) - timedelta(seconds=1)

    # Check if the first interval will already exceed the end time and adjust it accordingly
    if interval_end > datetime_end:
        interval_end = datetime_end

    # Create intervals until the end time is reached
    while interval_start < datetime_end:
        # Create a download interval for each teu_id
        for id in ids:
            download_intervals.append(DownloadInterval(
                id, interval_start, interval_end))

        # Increment to the next interval
        interval_start = interval_start + timedelta(days=interval_in_days)
        interval_end = interval_end + timedelta(days=interval_in_days)

        # Check if the end time will be exceeded and adjust the end time accordingly
        if interval_end > datetime_end:
            interval_end = datetime_end

    return download_intervals


def export_download_config(download_intervals, output_file):
    with open(output_file, mode='w', newline='') as csvfile:
        fieldnames = ['id', 'time_start', 'time_end']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        for download_week in download_intervals:
            writer.writerow({'id': download_week.teu_id, 'time_start': util.format_datetime_for_soap(
                download_week.starttime), 'time_end': util.format_datetime_for_soap(download_week.endtime)})
