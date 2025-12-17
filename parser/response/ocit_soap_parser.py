import json

from datetime import datetime


def json_object_parser(x):
    if isinstance(x, datetime):
        return x.strftime("%Y-%m-%d %H:%M:%S")
    raise TypeError("Unknown type")


def ocit_current_soap2json(response_soap):
    return json.loads(json.dumps(response_soap, default=json_object_parser))


def ocit_history_soap2json(response_soap):
    return json.loads(json.dumps(response_soap, default=json_object_parser))
